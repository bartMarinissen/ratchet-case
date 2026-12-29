"""test-5: pairs of one hinge each, to find out why the hinge drags when far open. See tests/test-5/.

  uv run --all-groups test_5.py       build, check and export to tests/test-5/: plate.3mf, and a picture of it

Every pair differs from the hinge of test-3 only in what PAIRS says. The numbers, as dots, are in no order, so that the pairs can be
compared without knowing which is which.
"""
from concurrent.futures import ProcessPoolExecutor
from dataclasses import dataclass
from pathlib import Path

import lib3mf
import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from manifold3d import Manifold

from full_case_draw import BOX, render
from hinge_draw import LID
from hinge_flats import Check, Hinge, check, flats_blocked, show
from hinge_shapes import both, rod, turn

OUT = Path(__file__).parent / "tests" / "test-5"
COLUMNS, SPACE = 6, 5.0
DOT, PITCH, SUNK, ROW = 1.7, 2.6, 0.6, 6       # the dots: size, distance, depth, and how many go in a row


@dataclass(frozen=True)
class Pair(Hinge):
    """One hinge between two small blocks."""
    wall: float = 2.0

    @property
    def front(self) -> float:
        return -10.0

    def marked(self, m: Manifold, number: int, z: float) -> Manifold:
        """As many dots as the number. Beside the hinge the rear edges stay clear of each other: they are not on trial."""
        rows = [ROW, number - ROW] if number > ROW else [number]
        for k, count in enumerate(rows):
            up = z + ((len(rows) - 1) / 2 - k) * PITCH
            for i in range(count):
                dot = Manifold.cylinder(1 + SUNK, DOT / 2, DOT / 2, 48).rotate((-90, 0, 0))
                m -= dot.translate(((i - (count - 1) / 2) * PITCH, self.front - 1, up))
        return m - both(rod(0.5, self.x_end + self.end_gap, self.x_end + 9))

    def halves(self, number: int) -> tuple[Manifold, Manifold]:
        return self.marked(self.bottom, number, -3.8), self.marked(self.lid, number, 4.0)


PAIRS: dict[int, Pair] = {
    1: Pair(cone_flat=0.05),
    2: Pair(),
    3: Pair(cone_angle=87),
    4: Pair(crease=0.125, ear_round=0.3),
    5: Pair(hollow_wide=0.05),
    6: Pair(flats_overlap=0.2),
    7: Pair(crease=0.125, ear_round=0.3, cone_flat=0.05),
    8: Pair(),
    9: Pair(cone_flat=0.05, hollow_wide=0.05),
    10: Pair(cone_under=0.1),
    11: Pair(cone_flat=0.1),
}


def checks(number: int) -> list[Check]:
    h = PAIRS[number]
    b, m = h.halves(number)
    one = len(b.decompose()) == 1 and len(m.decompose()) == 1
    hit = max((turn(m, float(a)) ^ b).volume() for a in np.arange(0, h.open_angle - 0.5, 5))
    # check() looks in steps of 0.1 mm where the snap lets go. These shapes shift that by a few hundredths, over its limit.
    most, home = flats_blocked(h, h.insertion_angle, 0.3), flats_blocked(h, h.insertion_angle, 0.1)
    snap = Check("snap of the flats", home < 0.01 and abs(most - h.flats_overlap) < 0.12 * h.flats_overlap,
                 f"{most:.2f} mm at 0.3 mm before home, {home:.2f} at 0.1 mm")
    return [*(c for c in check(h) if c.what != snap.what), snap, Check("numbered parts are one solid, and turn", one and hit < 0.05, f"worst overlap {hit:.3f} mm3")]


def laid_out() -> list[tuple[str, Manifold, bool]]:
    """Every lid behind its own bottom, as they go on the bed."""
    out = []
    for i, (n, h) in enumerate(PAIRS.items()):
        for k, (name, m) in enumerate(zip(("bottom", "lid"), h.halves(n))):
            m = m.rotate((180, 0, 0)) if name == "lid" else m
            x0, y0, z0, x1, y1, _ = m.bounding_box()
            column, row = i % COLUMNS, 2 * (i // COLUMNS) + k
            out.append((f"{n} {name}", m.translate((column * (x1 - x0 + SPACE) - x0, row * (y1 - y0 + SPACE) - y0, -z0)), name == "lid"))
    return out


def export(parts: list[tuple[str, Manifold, bool]], path: Path) -> None:
    model = lib3mf.get_wrapper().CreateModel()
    model.SetUnit(lib3mf.ModelUnit.MilliMeter)
    for name, m, _ in parts:
        whole, part = m.to_mesh(), model.AddMeshObject()
        part.SetName(name)
        part.SetGeometry([lib3mf.Position(tuple(p)) for p in whole.vert_properties[:, :3].tolist()],
                         [lib3mf.Triangle(tuple(t)) for t in whole.tri_verts.tolist()])
        model.AddBuildItem(part, lib3mf.get_wrapper().GetIdentityTransform())
    model.QueryWriter("3mf").WriteToFile(str(path))


def main() -> None:
    OUT.mkdir(parents=True, exist_ok=True)
    parts = laid_out()
    export(parts, OUT / "plate.3mf")
    sizes = np.array([m.bounding_box() for _, m, _ in parts])
    wide, deep = (sizes[:, k + 3].max() - sizes[:, k].min() for k in (0, 1))
    print(f"plate.3mf: {len(parts)} parts, {wide:.0f} x {deep:.0f} mm, "
          f"{sum(m.volume() for _, m, _ in parts) * 1.24e-3:.0f} g of PLA if it were solid")
    fig, ax = plt.subplots(figsize=(14, 10))
    render(ax, "The plate", [(m, LID if lid else BOX) for _, m, lid in parts], 50, 15)
    fig.tight_layout()
    fig.savefig(OUT / "test.png", dpi=70)
    with ProcessPoolExecutor(4) as pool:
        results = dict(zip(PAIRS, pool.map(checks, PAIRS)))
    good = True
    for n, found in results.items():
        print(f"{n}: {'; '.join(c.detail for c in found if c.what in ('snap of the flats', 'little play'))}")
        good &= show([c for c in found if not c.ok])
    if not good:
        raise SystemExit("some checks failed")


if __name__ == "__main__":
    main()
