"""Two-part hinge that snaps on the flats of its cones, and a test piece for it.

The lid has a solid knuckle with a 90 degree cone on each end; the bottom has
two C-shaped ears whose hollows the cones turn in. The opening of each C is a
little narrower than the cone across its flats. With the lid at SNAP degrees the
flats wedge the C open and it closes again behind them; at any other angle the
cone is far too wide for the opening. The flats taper, so the C opens gradually
and then snaps shut at once. Nothing flexes but the ears.

Same hinge frame as hinge.py, which also supplies the basic shapes.
"""
from pathlib import Path

import numpy as np
from manifold3d import Manifold

from hinge import (OPEN, REAR, SNAP, WAY_OUT, bevel, both, box, export, go, outline, rod,
                   turn)

R, ROOM_R = 4.5, 4.8    # knuckle and ears, and the hollows they turn in
HALF = 3.0          # half the knuckle's width
CONE_R = CONE = 3.5  # sharp 90 degree cone: radius of the base, and length
GAP, PLAY = 0.25, 0.1   # knuckle to ear; cone to hollow, along the axis
EAR = 3.5           # ear thickness: the C is open right through
MOUTH = 3.3         # opening of the C at its lips
BITE = 0.2          # how much wider the flats are at their widest
FLARE = 1.0         # how much wider the slot is at its entrance
FOOT = 6.5          # how far the ears reach down into the bottom
SOFT = 0.6          # chamfer on the ears
X0, X1 = HALF + GAP, HALF + GAP + EAR
LID_X = X1          # the lid has room for ears out to here


def cone(shift: float) -> Manifold:
    k = 1.0
    return Manifold.cylinder(CONE + k, CONE_R + k, 0, 128).rotate((0, 90, 0)).translate(
        (HALF - k + shift, 0, 0))


def across(uv: list[tuple[float, float]], x0: float, x1: float) -> Manifold:
    """Outline drawn along (u) and across (v) the slot, as a solid from x0 to x1."""
    return outline(uv).extrude(x1 - x0).rotate((90, 0, 90)).translate((x0, 0, 0)).rotate((WAY_OUT, 0, 0))


def ears() -> Manifold:
    block = box(X0, X1, -9, REAR, -FOOT, 0) ^ box(X0, X1, -R, R, -FOOT, 0) - bevel(60, -1)
    disc = rod(R, X0, X1 - SOFT) + Manifold.cylinder(SOFT, R, R - SOFT, 128).rotate(
        (0, 90, 0)).translate((X1 - SOFT, 0, 0))
    disc = disc ^ box(X0, X1, -9, REAR, -9, 9)
    m, f = MOUTH / 2, (MOUTH + FLARE) / 2
    lip = float(np.sqrt((CONE_R + PLAY) ** 2 - m ** 2))     # where the slot meets the hollow
    slot = across([(0, -m), (lip + 0.3, -m), (lip + 3, -f), (9, -f), (9, f), (lip + 3, f),
                   (lip + 0.3, m), (0, m)], X0 - 1, X1 + 1)
    end = rod(m, X0 - 1, X1 + 1)    # rounds the slot's inner end, where the C bends most
    return both(block + disc - cone(PLAY) - slot - end)


def cones() -> Manifold:
    """Both cones, for the closed lid."""
    wide, slim = (MOUTH + BITE) / 2, MOUTH / 2 - 0.05
    u = float(np.sqrt(CONE_R ** 2 - wide ** 2))     # the flats end here
    flats = across([(-u, -slim), (u, -wide), (u + 2, -wide), (u + 2, wide), (u, wide), (-u, slim)], -20, 20)
    return both(turn(cone(0.0).trim_by_plane((1, 0, 0), HALF - 0.01) ^ flats, -SNAP))


def cut_bottom(m: Manifold, half: float) -> Manifold:
    knuckle = rod(ROOM_R, -X0, X0)
    space = both(box(X0, X1, -R, 9, -FOOT, 9))
    return m - bevel(half, -1) - Manifold.batch_hull([knuckle, go(knuckle, 15)]) - space + ears()


def cut_lid(m: Manifold, half: float) -> Manifold:
    room = both(rod(ROOM_R, X0 - GAP, LID_X + 0.3))
    knuckle = rod(R, -HALF, HALF) ^ box(-HALF, HALF, -9, REAR, -9, 9)
    return m - bevel(half, 1) - room + knuckle + cones()


def opening_needed(lid_deg: float, dist: float) -> float:
    """How far the C must open to let the cone be here: both jaws moved apart."""
    ear, c = ears().trim_by_plane((1, 0, 0), 0), turn(cones(), lid_deg).trim_by_plane((1, 0, 0), 0)
    c = go(c, dist)
    n = np.array([0, -np.sin(np.radians(WAY_OUT)), np.cos(np.radians(WAY_OUT))])
    up, down = ear.trim_by_plane(tuple(n), 0), ear.trim_by_plane(tuple(-n), 0)

    def clear(s: float) -> bool:
        return ((up.translate(tuple(n * s / 2)) ^ c).volume()
                + (down.translate(tuple(-n * s / 2)) ^ c).volume()) < 1e-3
    lo, hi = 0.0, 8.0
    if clear(lo):
        return 0.0
    while hi - lo > 0.005:
        mid = (lo + hi) / 2
        lo, hi = (lo, mid) if clear(mid) else (mid, hi)
    return hi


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
    path = np.r_[np.arange(0, 1, 0.1), np.arange(1, 9, 0.25)]
    need = np.array([opening_needed(SNAP, float(d)) for d in path])
    check(f"snaps in at {SNAP} deg", hit < 0.05 and need[0] < 0.01 and need.max() < BITE + 0.03,
          f"C opens up to {need.max():.2f} mm, body in the way {hit:.2f} mm3")
    edge, start = path[need > 0.9 * need.max()].min(), path[need > 0.01].max()
    check("snappy", start - edge > 4 * edge, f"opens over {start - edge:.1f} mm, shuts in the last {edge:.1f} mm")
    steps = (0.6, 1.0, 1.5, 2.0, 3.0, 4.0, 5.0)
    other = {t: max(opening_needed(t, d) for d in steps) for t in range(0, OPEN + 1, 10)}
    print("     opening needed by lid angle: " + ", ".join(f"{t}: {v:.1f}" for t, v in other.items()))
    check("held away from the snap angle", min(v for t, v in other.items() if abs(t - SNAP) >= 20) > 3 * BITE,
          f"at least {min(v for t, v in other.items() if abs(t - SNAP) >= 20):.1f} mm from 20 deg away")
    play = max(max([0.0] + [float(d) for d in np.arange(0.05, 1, 0.05)
                            if (go(turn(cones(), t), float(d), a) ^ ears()).volume() < 1e-3])
               for t in (0, 40, SNAP, OPEN) for a in range(10, 370, 45))
    check("little play", play < 0.25, f"{play:.2f} mm at most")
    return good


if __name__ == "__main__":
    bottom, lid = test_piece()
    ok = report(bottom, lid)
    out = Path(__file__).parent / "case" / "hinge_test_c_ears"
    out.mkdir(parents=True, exist_ok=True)
    export(bottom, out / "test_bottom.stl")
    export(lid.rotate((180, 0, 0)), out / "test_lid.stl")
    if not ok:
        raise SystemExit("some checks failed")
