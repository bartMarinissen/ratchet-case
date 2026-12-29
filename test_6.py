"""test-6: a plain block with only pockets for sockets and the adapter, and their spring fingers. See tests/test-6/.

  uv run --all-groups test_6.py                    build, check and export to tests/test-6/, with pictures

The layout is the table below. Nothing in it is calculated, and it does not change with the case. The pockets for 4 to
8 mm and the 12-points are as far from each other and from the outside as at the right in front in grid_case.py.
"""
from dataclasses import dataclass
from functools import cached_property
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
from manifold3d import CrossSection, Manifold
from shapely import Point

import flexure
import inventory as inv
from full_case_draw import BOX, INK, render
from grid_case import GridCase
from hinge_flats import show
from hinge_layout import Thing
from hinge_shapes import export
from layout import CLR

OUT = Path(__file__).parent / "tests" / "test-6"
LENGTH, DEPTH = 88.0, 58.0
EVEN = (37.5, 127.5, 217.5, 307.5)
TWELVE = (47.5, 137.5, 227.5, 317.5)
# The middle of each pocket in mm, from the block's left front corner, and where its fingers are: degrees,
# counterclockwise from the right, seen from above.
LAYOUT: dict[str, tuple[float, float, tuple[float, ...]]] = {
    "adapter": (15.3, 11.86, (45, 135, 225, 315)),
    "15mm socket": (15.3, 42.6, (47.5, 132.5, 227.5, 312.5)),
    "5.5mm socket": (38.1, 11.86, EVEN),
    "5mm socket": (51.8, 11.86, EVEN),
    "4.5mm socket": (65.5, 11.86, EVEN),
    "4mm socket": (79.2, 11.86, EVEN),
    "8mm socket": (38.1, 27.89, (37.5, 117.5, 217.5, 297.5)),
    "7mm socket": (51.8, 27.89, EVEN),
    "6.5mm socket": (65.5, 27.84, EVEN),
    "6mm socket": (79.2, 27.79, EVEN),
    "3/8 12-point": (46.65, 46.74, (45, 135, 225, 315)),
    "5/16 12-point": (63.95, 45.74, TWELVE),
    "1/4 12-point": (79.15, 44.64, TWELVE),
}


def outside(name: str) -> float:
    """Diameter of the socket, or of the adapter's body."""
    if name == "adapter":
        return inv.REDUCER["body_dia"]
    size, kind = name.split()
    rows = inv.IMPERIAL_12PT if kind == "12-point" else inv.METRIC_6PT
    return float(next(s[3] for s in rows if s[0] == size))


@dataclass(frozen=True)
class Test6(GridCase):
    """The pockets and fingers of the case, in a block without hinges, latch, rim or lid."""

    @cached_property
    def planned(self) -> tuple[list[Thing], list[Thing], tuple[float, float, float, float], float, float]:
        things = [Thing(name, Point(x, y).buffer((outside(name) + CLR) / 2, 64)) for name, (x, y, _) in LAYOUT.items()]
        return things, [], (0.0, 0.0, 0.0, 0.0), LENGTH, DEPTH

    def has_fingers(self, name: str) -> bool:
        return name in LAYOUT

    @cached_property
    def places(self) -> dict[str, list[float]]:
        return {name: list(angles) for name, (_, _, angles) in LAYOUT.items()}

    @cached_property
    def fitted(self) -> tuple[Manifold, Manifold]:
        return self.blocks

    @cached_property
    def finger_cut(self) -> Manifold:
        return Manifold()


def picture(c: Test6, path: Path) -> None:
    """From an angle, and cut open above and below the pockets' floors."""
    fig = plt.figure(figsize=(17, 17))
    grid = fig.add_gridspec(2, 2, height_ratios=(1.5, 1))
    render(fig.add_subplot(grid[0, :]), "test-6", [(c.slotted, BOX), (c.springs, flexure.FINGER)], 50, 15, 1500)
    for k, (z, where) in enumerate(((-9.0, "above the pockets' floors"), (-20.0, "below them"))):
        ax = fig.add_subplot(grid[1, k])
        for m, color in ((c.slotted, BOX), (c.springs, flexure.FINGER)):
            for p in sorted(m.slice(z).to_polygons(), key=lambda p: -abs(CrossSection([p]).area())):
                hole = np.dot(p[:, 0], np.roll(p[:, 1], -1)) < np.dot(p[:, 1], np.roll(p[:, 0], -1))
                ax.fill(*np.array(p).T, fc="white" if hole else color, ec=INK, lw=0.8)
        for s in c.seats.values():
            ax.text(s.x, s.y, s.name.replace("mm socket", "").replace(" 12-point", "\n12-pt"), ha="center", va="center", fontsize=12, color=INK)
        ax.set(aspect="equal", title=f"Cut {-z:g} mm below the face, {where}")
        ax.axis("off")
    fig.tight_layout()
    fig.savefig(path, dpi=75)
    plt.close(fig)


def main() -> None:
    OUT.mkdir(parents=True, exist_ok=True)
    c = Test6()
    export(c.bottom, OUT / "piece.stl")
    x0, y0, z0, x1, y1, z1 = c.bottom.bounding_box()
    print(f"{x1 - x0:.1f} x {y1 - y0:.1f} x {z1 - z0:.1f} mm, {c.bottom.volume() / 1000:.0f} cm3")
    picture(c, OUT / "test.png")
    if not show(flexure.check(c)):
        raise SystemExit("some checks failed")


if __name__ == "__main__":
    main()
