"""Two-part snap hinge for the case, and a small test piece for it.

The lid carries one solid cylinder with a sharp 90 degree cone on each end; the
cones turn in hollows in two rigid ears on the bottom. A slot
leads into each hollow. The slot is narrower than the cone, and the cone has two
flats that let it into the slot only with the lid at SNAP degrees. Meant to be
snapped in once.

On the way in the slot's floor rises a few hundredths of a mm (PROFILE), until
the cones drop into the hollows. No part is made to flex: the plastic gives.

Hinge frame: X along the axis, Y to the rear, Z up; origin on the axis, which
lies in the parting plane. The rear face of the case is at y = REAR.
"""
from pathlib import Path

import numpy as np
import trimesh
from manifold3d import CrossSection, Manifold, OpType

OPEN = 110          # degrees; the bevelled rear edges then meet and stop the lid
SNAP = 80           # lid angle at which the cones fit the slots
WAY_OUT = 90 - SNAP  # the slot's direction in the YZ plane: straight out of the lid then
REAR = 4.1          # rear face of the case, from the axis
R, ROOM_R = 4.5, 4.8    # cylinder and ears, and the hollows they turn in
HALF = 9.0          # half the length of the lid's cylinder
CONE_R = CONE = 3.5  # 90 degree cone: radius of the base, and length
FLATS = 3.5         # width of the cone across its flats
SLOT = FLATS + 0.6  # width of the slot: 0.3 clear on each side
GAP = 0.25          # cylinder to ear, per side
PLAY = 0.1          # cone to hollow, along the axis
# (distance from home, how far each cone must give): slow rise, then the drop.
# Nearer than the first point the cone's own 45 degree flank lets it fall home.
PROFILE = [(0.2, 0.052), (1.2, 0.048), (2.5, 0.03), (4.5, 0.01), (6.5, -0.05), (9.0, -0.3)]
PEAK = PROFILE[0][1]
LID_Z = 13.6        # outside height of the lid
EAR = 5.0           # ear thickness
GIVE = 0.1          # a cone gives no more than this by hand
# Next two: finite element models of both halves (PLA, 2 GPa), in series; redo if
# the shape changes. Lid 7900 N/mm, ear 4600 N/mm: the ears do most of the giving.
CONE_STIFF = 2900.0   # N per mm, at the cone
CONE_STRESS = 550.0   # MPa per mm: peak, in the corner at an ear's foot
SOFT = 0.6          # chamfer on the ears
X0, X1 = HALF + GAP, HALF + GAP + EAR


def both(m: Manifold) -> Manifold:
    return m + m.mirror((1, 0, 0))


def outline(points: list[tuple[float, float]]) -> CrossSection:
    section = CrossSection([points])
    assert section.area() > 0, "outline must run counterclockwise"
    return section


def along_x(yz: list[tuple[float, float]], x0: float, x1: float) -> Manifold:
    return outline(yz).extrude(x1 - x0).rotate((90, 0, 90)).translate((x0, 0, 0))


def along_y(xz: list[tuple[float, float]], y0: float, y1: float) -> Manifold:
    return outline(xz).extrude(y1 - y0).rotate((90, 0, 0)).translate((0, y1, 0))


def rod(r: float, x0: float, x1: float) -> Manifold:
    return Manifold.cylinder(x1 - x0, r, r, 96).rotate((0, 90, 0)).translate((x0, 0, 0))


def box(x0: float, x1: float, y0: float, y1: float, z0: float, z1: float) -> Manifold:
    return Manifold.cube((x1 - x0, y1 - y0, z1 - z0)).translate((x0, y0, z0))


def turn(m: Manifold, deg: float) -> Manifold:
    """Open by deg: the lid swings up and to the rear."""
    return m.rotate((-deg, 0, 0))


def go(m: Manifold, dist: float, angle: float = WAY_OUT) -> Manifold:
    """Move in the YZ plane; angle 0 is to the rear, 90 is up."""
    a = np.radians(angle)
    return m.translate((0, dist * np.cos(a), dist * np.sin(a)))


def cone(shift: float) -> Manifold:
    """The +X cone, moved outward by shift; the base runs on inward."""
    k = 1.0
    return Manifold.cylinder(CONE + k, CONE_R + k, 0, 96).rotate((0, 90, 0)).translate(
        (HALF - k + shift, 0, 0))


def flatted(m: Manifold, width: float) -> Manifold:
    """m cut to this width across the slot's direction, for the lid at SNAP."""
    return m ^ box(-50, 50, -50, 50, -width / 2, width / 2).rotate((WAY_OUT, 0, 0))


def bevel(half: float, up: int) -> Manifold:
    """Takes the rear edge off a half, so the lid can swing to OPEN."""
    t = np.tan(np.radians(OPEN / 2))
    wedge = [(0, 0.0), (REAR + 5, 0.0), (REAR + 5, up * t * (REAR + 5))]
    return along_x(wedge if up > 0 else wedge[::-1], -half, half)


def ears() -> Manifold:
    block = box(X0, X1, -R, R, -8, 0) - bevel(60, -1)
    disc = rod(R, X0, X1 - SOFT) + Manifold.cylinder(SOFT, R, R - SOFT, 96).rotate(
        (0, 90, 0)).translate((X1 - SOFT, 0, 0))
    disc = disc ^ box(X0, X1, -9, REAR, -9, 9)
    stops = [flatted(go(cone(-bend), dist), SLOT) for dist, bend in [(0.0, PEAK), *PROFILE]]
    channel = Manifold.batch_boolean(
        [Manifold.batch_hull([a, b]) for a, b in zip(stops, stops[1:])], OpType.Add)
    return both((block ^ box(X0, X1, -9, REAR, -20, 9)) + disc - cone(PLAY) - channel)


def cylinder_room() -> Manifold:
    """Room in the bottom for the cylinder to turn, and to leave along the slots."""
    c = rod(ROOM_R, -X0, X0)
    return Manifold.batch_hull([c, go(c, 15)])


def cut_bottom(m: Manifold, half: float) -> Manifold:
    """Bottom half with this hinge worked in; m must reach y = REAR, z = 0."""
    ear_space = both(box(X0, X1, -R, 9, -8, 9))  # cleared first: keeps the hollows open
    return m - bevel(half, -1) - cylinder_room() - ear_space + ears()


def cones(squeeze: float = 0.0) -> Manifold:
    """Both cones, for the closed lid; squeeze moves them inward, as when they give."""
    c = cone(0.0).trim_by_plane((1, 0, 0), HALF - 0.01)
    return both(turn(flatted(c, FLATS), -SNAP).translate((-squeeze, 0, 0)))


def cut_lid(m: Manifold, half: float) -> Manifold:
    room = both(rod(ROOM_R, X0 - GAP, X1 + 0.3))
    cylinder = rod(R, -HALF, HALF) ^ box(-HALF, HALF, -9, REAR, -9, 9)
    return m - bevel(half, 1) - room + cylinder + cones()


# ---------------------------------------------------------------- checks
def bend_at(ear: Manifold, lid_deg: float, dist: float, angle: float = WAY_OUT) -> float:
    """How far the cones must give with the lid at this angle and place."""
    def clear(s: float) -> bool:
        return (go(turn(cones(s), lid_deg), dist, angle) ^ ear).volume() < 1e-4
    lo, hi = 0.0, CONE + 0.4
    if clear(lo):
        return 0.0
    while hi - lo > 0.001:
        mid = (lo + hi) / 2
        lo, hi = (lo, mid) if clear(mid) else (mid, hi)
    return hi


def cone_force(bend: float) -> float:
    """Sideways force to push one cone in, N."""
    return CONE_STIFF * bend


def push(dists: np.ndarray, bends: np.ndarray, mu: float = 0.3) -> np.ndarray:
    """Push needed per hinge (two cones) on the way in; negative: it pulls itself in."""
    slope = -np.gradient(bends, dists)      # bend gained per mm further in
    return 2 * np.array([cone_force(b) * (k + mu) / (1 - k * mu) if k > -mu else
                         cone_force(b) * (k + mu) / (1 + abs(k) * mu)
                         for b, k in zip(bends, slope)])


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

    e, limit = ears(), GIVE
    # Snapping in, with the lid at SNAP.
    path = np.arange(0.0, 9.0, 0.1)
    bends = np.array([bend_at(e, SNAP, float(d)) for d in path])
    plain = lid - both(rod(CONE_R + 0.2, HALF, HALF + 4) ^ box(HALF, X1, -R, R, -R, R))
    hit = max((go(turn(plain, SNAP), float(d)) ^ bottom).volume() for d in np.arange(0, 16, 0.5))
    check(f"snaps in at {SNAP} deg", 0.03 < bends.max() < 0.055 and hit < 0.05,
          f"cones give up to {bends.max():.3f} mm, body in the way {hit:.2f} mm3")
    edge = path[bends > 0.9 * bends.max()].min()    # the drop starts here
    start = path[bends > 0.006].max()
    check("snappy", edge < 0.5 and bends[0] < 0.01 and start - edge > 5 * edge,
          f"bend builds up over the {start - edge:.1f} mm before, then drops to nothing in the last {edge:.1f} mm")

    # Any other lid angle, and any other direction: worst place within 6 mm.
    steps = np.array([0.6, 1.0, 1.5, 2.0, 3.0, 4.0, 5.0])
    need = {t: max(bend_at(e, t, float(d)) for d in steps) for t in range(0, OPEN + 1, 5)}
    print("     bend needed to leave by the slot: " + ", ".join(f"{t}: {v:.1f}" for t, v in need.items()))
    loose = [t for t, v in need.items() if v < limit]
    check(f"slot is shut except near {SNAP} deg", all(abs(t - SNAP) <= 5 for t in loose),
          f"passes only at {loose} deg")
    other = min(max(bend_at(e, t, float(d), a) for d in steps)
                for t in (0, 40, SNAP, OPEN) for a in range(WAY_OUT + 45, WAY_OUT + 316, 45))
    check("held in all other directions", other > 1, f"bend needed at least {other:.1f} mm")

    print(f"     peak stress when snapping in: about {CONE_STRESS * bends.max():.0f} MPa "
          "(PLA: 50-60 along the layers, 25-35 across them)")
    f_in, f_out = push(path, bends).max(), -push(path, bends, -0.3).min()
    print(f"     push in: {f_in:.0f} N per hinge; pull out at {SNAP} deg: {f_out:.0f} N (friction 0.3)")
    return good


def export(m: Manifold, path: Path) -> None:
    mesh = m.translate((0, 0, -m.bounding_box()[2])).to_mesh()
    trimesh.Trimesh(mesh.vert_properties[:, :3], mesh.tri_verts, process=False).export(path)


def test_block(z_mid: float, z_out: float) -> Manifold:
    """Stretch of the case's rear edge, its outer edges chamfered."""
    c = 2.0
    outer = z_out - c if z_out > z_mid else z_out + c
    small = box(-24 + c, 24 - c, -14 + c, REAR - c, min(z_mid, z_out), max(z_mid, z_out))
    corner = box(-24 + c, 24 - c, -14, REAR, min(z_mid, outer), max(z_mid, outer))
    side = box(-24, 24, -14 + c, REAR - c, min(z_mid, outer), max(z_mid, outer))
    return Manifold.batch_hull([corner, side, small])


def test_piece() -> tuple[Manifold, Manifold]:
    """The lid part at its real height; the bottom only as high as the hinge needs."""
    return cut_bottom(test_block(0, -10), 40), cut_lid(test_block(0, LID_Z), 40)


if __name__ == "__main__":
    bottom, lid = test_piece()
    ok = report(bottom, lid)
    out = Path(__file__).parent / "case" / "hinge_test"
    out.mkdir(parents=True, exist_ok=True)
    export(bottom, out / "test_bottom.stl")
    export(lid.rotate((180, 0, 0)), out / "test_lid.stl")
    if not ok:
        raise SystemExit("some checks failed")
