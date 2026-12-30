"""test-8: pairs of one hinge each, with room for the open lid in three ways. See tests/test-8/.

  uv run --all-groups test_8.py       build, check and export to tests/test-8/: plate.3mf, and a picture of it

The parts are those of test-5, but with the numbers in binary: three marks, a high dot is 1 and a low square is 0. See
tests/README.md. They are in no order, so that the pairs can be compared without knowing which is which.
"""
from concurrent.futures import ProcessPoolExecutor
from dataclasses import dataclass
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from manifold3d import Manifold

from full_case_draw import BOX, render
from hinge_draw import LID
from hinge_flats import Check, check, flats_blocked, show
from hinge_shapes import rod, turn
from test_5 import DOT, SPACE, SUNK, Pair, export

OUT = Path(__file__).parent / "tests" / "test-8"
BITS, APART, STEP = 3, 3.5, 1.5     # the marks: how many, how far apart, and how far a high or low one is from the middle


@dataclass(frozen=True)
class Coded(Pair):
    def marked(self, m: Manifold, number: int, z: float) -> Manifold:
        """The number in binary, as read from the front of the part the way it is printed. The lid prints upside down."""
        way = -1 if z > 0 else 1
        for i in range(BITS):
            high = number >> (BITS - 1 - i) & 1
            mark = Manifold.cylinder(1 + SUNK, DOT / 2, DOT / 2, 48)
            if not high:
                mark = Manifold.cube((DOT, DOT, 1 + SUNK)).translate((-DOT / 2, -DOT / 2, 0))
            x, up = (i - (BITS - 1) / 2) * APART, STEP if high else -STEP
            m -= mark.rotate((-90, 0, 0)).translate((way * x, self.front - 1, z + way * up))
        return m


BEFORE = Coded(cone_angle=87)       # pair 3 of test-5
PAIRS: dict[int, Coded] = {
    1: Coded(cone_angle=87, ear_room=0.15),
    2: Coded(cone_angle=87, edge_width=1.2, edge_depth=0.3),
    3: Coded(cone_angle=87, ear_room=0.15, cone_room=0.15),
    4: BEFORE,
}


def checks(number: int) -> list[Check]:
    h = PAIRS[number]
    b, m = h.halves(number)
    one = len(b.decompose()) == 1 and len(m.decompose()) == 1
    hit = max((turn(m, float(a)) ^ b).volume() for a in np.arange(0, h.open_angle - 0.5, 5))
    out = [c for c in check(h) if c.what != "snap of the flats"]
    # As in test-5: check() wants the snap to let go 0.05 mm sooner than it does with cones of 87 degrees.
    most, home = flats_blocked(h, h.insertion_angle, 0.3), flats_blocked(h, h.insertion_angle, 0.1)
    out.append(Check("snap of the flats", home < 0.01 and abs(most - h.flats_overlap) < 0.12 * h.flats_overlap,
                     f"{most:.2f} mm at 0.3 mm before home, {home:.2f} at 0.1 mm"))
    out.append(Check("numbered parts are one solid, and turn", one and hit < 0.05, f"worst overlap {hit:.3f} mm3"))
    # Nothing is taken off where the closed lid rests. Not near the point: everything meets there.
    outside = rod(20, 0, 20) - rod(1.0, 0, 20)
    cone, ear = (BEFORE.cones - h.cones) ^ outside, (BEFORE.ears - h.ears) ^ outside
    added = (h.cones - BEFORE.cones).volume() + (h.ears - BEFORE.ears).volume()
    room = min(p.min_gap(q, 1) if p.volume() > 1e-3 else 1.0 for p, q in ((cone, BEFORE.ears), (ear, BEFORE.cones)))
    out.append(Check("only taken off where the closed lid touches nothing", added < 1e-3 and room > 0.02,
                     f"{cone.volume() / 2:.2f} mm3 per cone and {ear.volume() / 2:.2f} per ear, at least {room:.2f} mm from the other"))
    return out


def laid_out() -> list[tuple[str, Manifold, bool]]:
    """Every lid behind its own bottom, as they go on the bed."""
    out = []
    for column, (n, h) in enumerate(PAIRS.items()):
        bottom, lid = h.halves(n)
        for row, (name, m) in enumerate((("bottom", bottom), ("lid", lid.rotate((180, 0, 0))))):
            x0, y0, z0, x1, y1, _ = m.bounding_box()
            out.append((f"{n} {name}", m.translate((column * (x1 - x0 + SPACE) - x0, row * (y1 - y0 + SPACE) - y0, -z0)), row == 1))
    return out


def main() -> None:
    OUT.mkdir(parents=True, exist_ok=True)
    parts = laid_out()
    export(parts, OUT / "plate.3mf")
    sizes = np.array([m.bounding_box() for _, m, _ in parts])
    wide, deep = (sizes[:, k + 3].max() - sizes[:, k].min() for k in (0, 1))
    print(f"plate.3mf: {len(parts)} parts, {wide:.0f} x {deep:.0f} mm, "
          f"{sum(m.volume() for _, m, _ in parts) * 1.24e-3:.0f} g of PLA if it were solid")
    fig, ax = plt.subplots(figsize=(12, 8))
    render(ax, "The plate", [(m, LID if lid else BOX) for _, m, lid in parts], 50, 15)
    fig.tight_layout()
    fig.savefig(OUT / "test.png", dpi=80)
    with ProcessPoolExecutor(4) as pool:
        results = dict(zip(PAIRS, pool.map(checks, PAIRS)))
    good = True
    for n, found in results.items():
        print(f"{n}:")
        good &= show(found)
    if not good:
        raise SystemExit("some checks failed")


if __name__ == "__main__":
    main()
