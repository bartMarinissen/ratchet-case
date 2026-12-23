"""Two-part hinge that snaps on the flats of its cones, and a test piece for it.

The lid has a solid knuckle with a cone on each end; the bottom has two ears,
closed on the outside, with hollows the cones turn in. A slot as deep as the cone
leads straight up out of each hollow, so it prints without support and the closed
lid covers it. The slot has a lip on both sides, and each cone has two flats that
snap between the lips with the lid at SNAP degrees; at any other angle the cone is
too wide. The flats taper, so the resistance builds gradually and then lets go at
once.

Same hinge frame as hinge.py, which also supplies the basic shapes.
"""
from pathlib import Path

import numpy as np
import trimesh
from manifold3d import Manifold

from hinge import OPEN, REAR, bevel, both, box, export, outline, rod, turn

SNAP = 45           # lid angle at which the cones fit the slots
WAY_OUT = 90        # the slot's direction in the YZ plane: straight up

R, ROOM_R = 4.5, 4.65    # knuckle and ears, and the hollows they turn in
HALF = 3.0          # half the knuckle's width
CONE = 3.5          # length of the cones and depth of the hollows: the tips touch
HOLLOW, POINT = 90, 89  # full angle of the hollow, and of the sharper cone in it
HOLLOW_R, CONE_R = (CONE * float(np.tan(np.radians(a / 2))) for a in (HOLLOW, POINT))
GAP = 0.125         # knuckle to ear, per side
FIT = 0.0           # clearance of the cones in their hollows, along the axis
EAR = 5.0           # ear thickness; closes the outside behind the cone
LIP = 1.65          # half the width between the lips
BITE = 0.25         # how much wider the cone is across its flats, both sides together
FLARE = 0.5         # how much wider the slot is at its entrance, per side
FOOT = 6.5          # how far the ears reach down into the bottom
SOFT = 0.6          # chamfer on the ears
X0, X1 = HALF + GAP, HALF + GAP + EAR
LID_X = X1          # the lid has room for ears out to here


def go(m: Manifold, dist: float, angle: float = WAY_OUT) -> Manifold:
    """Move in the YZ plane; angle 0 is to the rear, 90 is up."""
    a = np.radians(angle)
    return m.translate((0, dist * np.cos(a), dist * np.sin(a)))


def cone(r: float, shift: float = 0.0) -> Manifold:
    """The +X cone or its hollow, by the radius of its base; it runs on inward."""
    k = 1.0
    return Manifold.cylinder(CONE + k, r * (CONE + k) / CONE, 0, 360).rotate((0, 90, 0)).translate(
        (HALF - k + shift, 0, 0))


def across(uv: list[tuple[float, float]], x0: float, x1: float) -> Manifold:
    """Outline drawn along (u) and across (v) the slot, as a solid from x0 to x1."""
    return outline(uv).extrude(x1 - x0).rotate((90, 0, 90)).translate((x0, 0, 0)).rotate((WAY_OUT, 0, 0))


def slot() -> Manifold:
    """The +X slot, no deeper than the cone."""
    at = float(np.sqrt((HOLLOW_R - GAP + FIT) ** 2 - LIP ** 2))     # where it meets the hollow
    side = [(at + 0.3, LIP), (at + 3, LIP + FLARE), (9, LIP + FLARE)]
    wide = across([(0, -LIP), *((u, -v) for u, v in side), *side[::-1], (0, LIP)], X0 - 1, X1 + 1)
    hollow = cone(HOLLOW_R, FIT)
    return wide ^ Manifold.batch_hull([hollow, go(hollow, 15)])


def ears() -> Manifold:
    block = box(X0, X1, -9, REAR, -FOOT, 0) ^ box(X0, X1, -R, R, -FOOT, 0) - bevel(60, -1)
    disc = rod(R, X0, X1 - SOFT) + Manifold.cylinder(SOFT, R, R - SOFT, 128).rotate(
        (0, 90, 0)).translate((X1 - SOFT, 0, 0))
    disc = disc ^ box(X0, X1, -9, REAR, -9, 9)
    return both(block + disc - cone(HOLLOW_R, FIT) - slot())


def cones() -> Manifold:
    """Both cones, for the closed lid."""
    wide, slim = LIP + BITE / 2, LIP - 0.05
    u = float(np.sqrt(CONE_R ** 2 - wide ** 2))     # the flats are widest here
    flats = across([(-9, -slim), (-u, -slim), (u, -wide), (9, -wide), (9, wide), (u, wide), (-u, slim), (-9, slim)],
                   -20, 20)
    return both(turn(cone(CONE_R).trim_by_plane((1, 0, 0), HALF - 0.01) ^ flats, -SNAP))


def cut_bottom(m: Manifold, half: float) -> Manifold:
    knuckle = rod(ROOM_R, -X0, X0)
    space = both(box(X0, X1, -R, 9, -FOOT, 9))
    return m - bevel(half, -1) - Manifold.batch_hull([knuckle, go(knuckle, 15)]) - space + ears()


def cut_lid(m: Manifold, half: float) -> Manifold:
    room = both(rod(ROOM_R, X0 - GAP, LID_X + 0.15))
    knuckle = rod(R, -HALF, HALF) ^ box(-HALF, HALF, -9, REAR, -9, 9)
    return m - bevel(half, 1) - room + knuckle + cones()


def opening_needed(ear: Manifold, lid_cones: Manifold, dist: float) -> float:
    """How far the lips are in the way of the +X cone here, both sides together."""
    c = go(lid_cones, dist).trim_by_plane((1, 0, 0), 0)
    n = np.array([0, -np.sin(np.radians(WAY_OUT)), np.cos(np.radians(WAY_OUT))])
    one, two = (ear.trim_by_plane((1, 0, 0), 0).trim_by_plane(tuple(s * n), 0) for s in (1, -1))

    def clear(s: float) -> bool:
        return bool((one.translate(tuple(n * s / 2)) ^ c).volume()
                    + (two.translate(tuple(-n * s / 2)) ^ c).volume() < 1e-3)
    lo, hi = 0.0, 8.0
    if clear(lo):
        return 0.0
    while hi - lo > 0.005:
        mid = (lo + hi) / 2
        lo, hi = (lo, mid) if clear(mid) else (mid, hi)
    return hi


def overhang(m: Manifold) -> float:
    """Area of the undersides that lean out more than 46 degrees, printed as it stands.

    The face on the bed does not count."""
    q = m.to_mesh()
    t = trimesh.Trimesh(q.vert_properties[:, :3], q.tri_verts, process=False)
    steep = t.face_normals[:, 2] < -np.sin(np.radians(46))
    return float(t.area_faces[steep & (t.triangles_center[:, 2] > t.bounds[0, 2] + 0.01)].sum())


def test_block(z_out: float) -> Manifold:
    """Just enough of the case around the hinge to hold it; outer edges chamfered."""
    c, w, y = 1.0, LID_X + 3.0, -ROOM_R - 3.0
    z = z_out - np.sign(z_out) * c
    return Manifold.batch_hull([
        box(-w + c, w - c, y + c, REAR - c, min(0, z_out), max(0, z_out)),
        box(-w + c, w - c, y, REAR, min(0, z), max(0, z)),
        box(-w, w, y + c, REAR - c, min(0, z), max(0, z))])


def test_piece() -> tuple[Manifold, Manifold]:
    """Both lower than in the real case, for a quick print."""
    return cut_bottom(test_block(-7.5), 40), cut_lid(test_block(8.0), 40)


def report(bottom: Manifold, lid: Manifold) -> bool:
    good = True

    def check(what: str, ok: bool, detail: str) -> None:
        nonlocal good
        good &= bool(ok)
        print(f"{'ok  ' if ok else 'FAIL'} {what}: {detail}")

    for name, m in (("bottom", bottom), ("lid", lid)):
        check(f"{name} is one solid", len(m.decompose()) == 1, f"{m.volume() / 1000:.1f} cm3")
    worst = max(((turn(lid, t) ^ bottom).volume(), t) for t in np.arange(0, OPEN - 0.5, 1.0))
    check(f"turns freely to {OPEN - 1} deg", worst[0] < 0.05, f"worst overlap {worst[0]:.3f} mm3 at {worst[1]:.0f}")
    stop = (turn(lid, OPEN + 4) ^ bottom).volume()
    check(f"stops at {OPEN} deg", stop > 1, f"overlap {stop:.0f} mm3 four degrees further")
    plain = lid - both(rod(CONE_R + 0.2, HALF, HALF + 4))
    hit = max((go(turn(plain, SNAP), float(d)) ^ bottom).volume() for d in np.arange(0, 16, 0.5))
    ear, pins = ears(), cones()
    path = np.r_[np.arange(0, 1, 0.1), np.arange(1, 9, 0.25)]
    need = np.array([opening_needed(ear, turn(pins, SNAP), float(d)) for d in path])
    check(f"snaps in at {SNAP} deg", hit < 0.05 and need[0] < 0.01 and BITE - 0.06 < need.max() < BITE + 0.03,
          f"flats overlap the lips by up to {need.max():.2f} mm, body in the way {hit:.2f} mm3")
    edge, start = path[need > 0.9 * need.max()].min(), path[need > 0.01].max()
    check("snappy", start - edge > 4 * edge, f"builds up over {start - edge:.1f} mm, lets go in the last {edge:.1f} mm")
    steps = (0.6, 1.0, 1.5, 2.0, 3.0, 4.0, 5.0)
    other = {t: max(opening_needed(ear, turn(pins, t), d) for d in steps) for t in sorted({*range(0, OPEN + 1, 10), SNAP})}
    print("     overlap by lid angle: " + ", ".join(f"{t}: {v:.1f}" for t, v in other.items()))
    check("held away from the snap angle", min(v for t, v in other.items() if abs(t - SNAP) >= 20) > 3 * BITE,
          f"at least {min(v for t, v in other.items() if abs(t - SNAP) >= 20):.1f} mm from 20 deg away")
    play = max((d, t, a) for t in (0, 20, SNAP, 70, OPEN) for a in range(0, 360, 15)
               for d in (0.0, 0.02, 0.05, 0.1, 0.15, 0.2, 0.3) if (go(turn(pins, t), d, a) ^ ear).volume() < 1e-3)
    check("little play", play[0] < 0.2, f"{play[0]:.2f} mm at most, lid at {play[1]} deg")
    rim = (rod(R, X0, X1) - rod(HOLLOW_R, X0, X1)) ^ bevel(60, 1)
    check("slot hidden when closed", (slot() ^ rim).volume() < 1e-3, "none of it in the open rear bevel")
    steep = overhang(ear.trim_by_plane((0, 0, 1), -3))
    lean = overhang(pins.trim_by_plane((1, 0, 0), HALF + 0.01).rotate((180, 0, 0)))
    check("no overhang past 45 deg", steep < 0.05 and lean < 0.05, f"ears {steep:.2f} mm2, cones {lean:.2f} mm2")
    return good


if __name__ == "__main__":
    bottom, lid = test_piece()
    ok = report(bottom, lid)
    out = Path(__file__).parent / "case" / "hinge_test_flats"
    out.mkdir(parents=True, exist_ok=True)
    export(bottom, out / "test_bottom.stl")
    export(lid.rotate((180, 0, 0)), out / "test_lid.stl")
    if not ok:
        raise SystemExit("some checks failed")
