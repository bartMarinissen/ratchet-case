"""test-6: only sockets and their spring fingers, a corner of the 2 x 6 case and the pocket for 15 mm. See tests/test-6/.

  uv run --all-groups test_6.py                    build, check and export to tests/test-6/, with pictures

The corner is cut out of the bottom of grid_case.py: the pockets for 4 to 8 mm, at the right in front. The pocket for
15 mm is from the same case, moved next to them. There is no lid, hinge or latch.
"""
from dataclasses import dataclass
from functools import cached_property
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
from manifold3d import CrossSection, Manifold

import flexure
from full_case import union
from full_case_draw import BOX, INK, render
from grid_case import GridCase
from hinge_flats import Check, show
from hinge_shapes import box, export

OUT = Path(__file__).parent / "tests" / "test-6"
CORNER = [f"{size}mm socket" for size in ("8", "7", "6.5", "6", "5.5", "5", "4.5", "4")]
MOVED = "15mm socket"


@dataclass(frozen=True)
class Test6:
    """Settings in mm."""
    case: GridCase = GridCase()
    left: float = 64.0          # the corner starts here, and goes on to the outside
    rear: float = 37.4          # and it ends here, just in front of the 12-point sockets
    wall: float = 2.5           # around the pocket that is moved, at least

    @cached_property
    def corner(self) -> Manifold:
        """Where the case is as it is."""
        c = self.case
        return box(self.left, c.length / 2 + 1, -1, self.rear, -c.latch.bottom_height - 1, 0)

    @cached_property
    def shift(self) -> tuple[float, float, float]:
        s = self.case.seats[MOVED]
        right = max(slot.bounding_box()[3] for slot, _ in self.case.fingers[MOVED])
        return self.left - self.wall - right, self.rear / 2 - s.y, 0.0

    @cached_property
    def beside(self) -> tuple[Manifold, Manifold]:
        """The block with the pocket that is moved, without its fingers, and those."""
        c = self.case
        void, = (t.void for t in c.tools if t.name == MOVED)
        slots, fingers = (union(list(m)).translate(self.shift) for m in zip(*c.fingers[MOVED]))
        block = box(slots.bounding_box()[0] - self.wall, self.left, 0, self.rear, -c.latch.bottom_height, 0)
        return block - void.translate(self.shift) - slots, fingers

    @cached_property
    def fingers(self) -> Manifold:
        return (self.case.springs ^ self.corner) + self.beside[1]

    @cached_property
    def rest(self) -> Manifold:
        return (self.case.slotted ^ self.corner) + self.beside[0]

    @cached_property
    def piece(self) -> Manifold:
        return self.rest + self.fingers

    def middle(self, name: str) -> tuple[float, float]:
        s = self.case.seats[name]
        dx, dy, _ = self.shift if name == MOVED else (0.0, 0.0, 0.0)
        return s.x + dx, s.y + dy


def check(t: Test6) -> list[Check]:
    c = t.case
    corner = [slot for name in CORNER for slot, _ in c.fingers[name]]
    cut = sum((slot - t.corner).volume() for slot in corner)
    others = sum((slot ^ t.corner).volume() for name, made in c.fingers.items() if name not in CORNER for slot, _ in made)
    slots = union([slot for slot, _ in c.fingers[MOVED]]).translate(t.shift)
    x0, y0, _, _, y1, _ = t.piece.bounding_box()
    b = slots.bounding_box()
    around = min(b[0] - x0, b[1] - max(y0, 0), y1 - b[4])
    loose = [p for p in t.piece.decompose() if p.volume() > 0.01]
    changed = ((t.piece ^ t.corner) - c.bottom).volume() + ((c.bottom ^ t.corner) - t.piece).volume()
    apart = t.fingers.decompose()
    return [Check("the corner is as in the case", changed < 0.01, f"{changed:.4f} mm3 of difference"),
            Check("all of its slots are in it, and no others", cut < 0.01 and others < 0.01, f"{cut:.3f} and {others:.3f} mm3"),
            Check("four fingers in nine pockets", len(apart) == 36, f"{len(apart)}"),
            Check("walls around the pocket that is moved", around >= t.wall - 0.01, f"{around:.2f} mm"),
            Check("one piece", len(loose) == 1, f"{len(loose)}")]


def picture(t: Test6, path: Path) -> None:
    """From an angle, and cut open above and below the pockets' floors."""
    fig, axes = plt.subplots(3, 1, figsize=(13, 20), height_ratios=(1.2, 1, 1))
    render(axes[0], "test-6", [(t.rest, BOX), (t.fingers, flexure.FINGER)], 50, 15, 1400)
    x0, y0, _, x1, y1, _ = t.piece.bounding_box()
    for ax, z, where in ((axes[1], -9.0, "above the pockets' floors"), (axes[2], -20.0, "below them")):
        ax.set_facecolor("white")
        for m, color in ((t.rest, BOX), (t.fingers, flexure.FINGER)):
            section: CrossSection = m.slice(z)
            for p in sorted(section.to_polygons(), key=lambda p: -abs(CrossSection([p]).area())):
                inside = CrossSection([p]).area() <= 0
                ax.fill(*np.array(p).T, fc="white" if inside else color, ec=INK, lw=0.8)
        for name in (MOVED, *CORNER):
            ax.text(*t.middle(name), name.replace("mm socket", ""), ha="center", va="center", fontsize=15, color=INK)
        ax.set(xlim=(x0 - 1, x1 + 1), ylim=(y0 - 1, y1 + 1), aspect="equal", title=f"Cut {-z:g} mm below the face, {where}")
        ax.axis("off")
    fig.tight_layout()
    fig.savefig(path, dpi=80)
    plt.close(fig)


def main() -> None:
    OUT.mkdir(parents=True, exist_ok=True)
    t = Test6()
    export(t.piece, OUT / "piece.stl")
    x0, y0, z0, x1, y1, z1 = t.piece.bounding_box()
    print(f"{x1 - x0:.1f} x {y1 - y0:.1f} x {z1 - z0:.1f} mm, {t.piece.volume() / 1000:.0f} cm3")
    picture(t, OUT / "test.png")
    if not show(check(t)):
        raise SystemExit("some checks failed")


if __name__ == "__main__":
    main()
