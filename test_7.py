"""test-7: a block with three pockets, to feel how a socket goes in with two new fingers. See tests/test-7/.

  uv run --all-groups test_7.py                    build, check and export to tests/test-7/, with a picture

The pocket for 15 mm and that for 4 mm with one dot have the finger of flexure.py. In the one with two dots it has the
same top 1 mm lower, so that it is no higher than the finger of test-6. The layout is the table below.
"""
from dataclasses import dataclass, replace
from functools import cached_property
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
from manifold3d import CrossSection, Manifold
from shapely import Point

import flexure
from flexure import Finger
from full_case import Tool, union
from full_case_draw import BOX, INK, render
from grid_case import GridCase
from hinge_flats import Check, show
from hinge_layout import Thing
from hinge_shapes import export
from layout import CLR
from test_6 import EVEN, outside

OUT = Path(__file__).parent / "tests" / "test-7"
LENGTH, DEPTH = 64.5, 31.5
# As in test_6.py: name, the middle of the pocket from the left front corner, and the angles of its fingers.
Pocket = tuple[str, float, float, tuple[float, ...]]
NEW: tuple[Pocket, ...] = (("15mm socket", 15.1, 15.75, (47.5, 132.5, 227.5, 312.5)), ("4mm socket", 37.5, 15.75, EVEN))
LOWER: tuple[Pocket, ...] = (("4mm socket", 54.5, 15.75, EVEN),)
DOTS = ((37.5, 1), (54.5, 2))    # in front of the pockets for 4 mm: x, and how many


def lowered(f: Finger, by: float) -> Finger:
    """The same top, this much lower. Below it the finger gets shorter bit by bit; its root stays where it is."""
    def down(y: float) -> float:
        t = float(np.clip((y + 4) / 8.3, 0, 1))
        return round(y - by * (3 * t ** 2 - 2 * t ** 3), 3)
    return replace(f, spline=tuple((x, down(y)) for x, y in f.spline))


@dataclass(frozen=True)
class Block(GridCase):
    """Some of the pockets, in a block without hinges, latch, rim or lid."""
    pockets: tuple[Pocket, ...] = NEW

    @cached_property
    def planned(self) -> tuple[list[Thing], list[Thing], tuple[float, float, float, float], float, float]:
        return [], [], (0.0, 0.0, 0.0, 0.0), LENGTH, DEPTH

    @cached_property
    def tools(self) -> list[Tool]:
        return [self.tool(Thing(name, Point(x, y).buffer((outside(name) + CLR) / 2, 64))) for name, x, y, _ in self.pockets]

    @cached_property
    def places(self) -> dict[str, list[float]]:
        return {name: list(angles) for name, _, _, angles in self.pockets}

    @cached_property
    def fitted(self) -> tuple[Manifold, Manifold]:
        return self.blocks

    @cached_property
    def finger_cut(self) -> Manifold:
        return Manifold()


def dots() -> Manifold:
    """Shallow cones in the face, 1.2 mm deep."""
    cone = Manifold.cylinder(1.21, 0.3, 1.5, 48).translate((0, 0, -1.2))
    return union([cone.translate((x - LENGTH / 2 + (k - (many - 1) / 2) * 4, 3.0, 0)) for x, many in DOTS for k in range(many)])


def picture(rest: Manifold, fingers: Manifold, new: Block, low: Block, path: Path) -> None:
    fig = plt.figure(figsize=(16, 17))
    grid = fig.add_gridspec(2, 3, height_ratios=(1, 1.25))
    render(fig.add_subplot(grid[0, :]), "test-7", [(rest, BOX), (fingers, flexure.FINGER)], 50, 15, 1500)
    for k, (c, name, title) in enumerate(((new, "15mm socket", "15 mm"), (new, "4mm socket", "One dot: 4 mm"), (low, "4mm socket", "Two dots: 4 mm, 1 mm lower"))):
        s, ax = c.seats[name], fig.add_subplot(grid[1, k])
        for m, color in ((rest, BOX), (fingers, flexure.FINGER)):
            cut: CrossSection = m.translate((-s.x, -s.y, 0)).rotate((0, 0, -c.places[name][0])).rotate((-90, 0, 0)).slice(0)
            for p in sorted(cut.to_polygons(), key=lambda p: -abs(CrossSection([p]).area())):
                ax.fill(*np.array(p).T, fc=color, ec=INK, lw=0.9)
        contact = s.up + c.finger.contact[1]
        ax.axhline(contact, color="#c0392b", lw=1.2, ls="--")
        ax.set(xlim=(s.r - 5, s.r + 4.5), ylim=(-30.5, 1), aspect="equal", title=f"{title}\nsticks out most {-contact:.1f} mm below the face")
        ax.axis("off")
    fig.tight_layout()
    fig.savefig(path, dpi=75)
    plt.close(fig)


def main() -> None:
    OUT.mkdir(parents=True, exist_ok=True)
    new = Block()
    low = Block(finger=lowered(new.finger, 1.0), pockets=LOWER, finger_max=new.finger_min)
    marks, fingers = dots(), new.springs + low.springs
    rest = (new.slotted ^ low.slotted) - marks
    piece = rest + fingers
    export(piece, OUT / "piece.stl")
    x0, y0, z0, x1, y1, z1 = piece.bounding_box()
    print(f"{x1 - x0:.1f} x {y1 - y0:.1f} x {z1 - z0:.1f} mm, {piece.volume() / 1000:.0f} cm3")
    picture(rest, fingers, new, low, OUT / "test.png")
    holes = [union([*(t.void for t in c.tools), *(slot for made in c.fingers.values() for slot, _ in made)]) for c in (new, low)]
    top = [float(f.curve[:, 1].max()) for f in (new.finger, low.finger)]
    parts, between, near = len([p for p in piece.decompose() if p.volume() > 0.01]), holes[0].min_gap(holes[1], 9), marks.min_gap(holes[0] + holes[1], 9)
    checks = [Check("one piece, with twelve fingers", parts == 1 and len(fingers.decompose()) == 12, f"{parts}, {len(fingers.decompose())}"),
              Check("walls between the two kinds of pockets", between >= 1.5, f"{between:.2f} mm"),
              Check("walls from the dots to the pockets", near >= 0.8, f"{near:.2f} mm"),
              Check("the lower finger ends 1 mm lower", abs(top[0] - top[1] - 1) < 0.02, f"{top[0]:.2f} and {top[1]:.2f} mm above the pocket's floor"),
              Check("both stick out as far", abs(new.finger.contact[0] - low.finger.contact[0]) < 0.005, f"{-new.finger.contact[0]:.3f} and {-low.finger.contact[0]:.3f} mm")]
    good = show(checks)
    for c, title in ((new, "One dot"), (low, "Two dots")):
        print(title)
        good &= show(flexure.check(c))
    if not good:
        raise SystemExit("some checks failed")


if __name__ == "__main__":
    main()
