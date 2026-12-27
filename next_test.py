"""The next test print: a small case that collects what is on trial. What is tested, and how: NEXT_TEST.md.

  uv run --all-groups next_test.py              build, check and export to case/next_test/
  uv run --all-groups next_test.py length=80    the same with other settings
  uv run --all-groups next_test.py draw         pictures of it: test.png, fingers.png and side.png

It is the small case of hinge_latch_test.py, so it follows the case of grid_case.py: hinges, air between the halves,
shadow line, heights and round edges. Only what is on trial is different, and is set here:

1. The latch of latch_test.py.
2. The spring fingers of flexure.py, in a pocket for a socket of 10 mm and one of 15 mm. One more is on the left side of the
   case, where it is easy to get at.
3. The hinge of hinge_flats.py. That one is not set here: it is new, but the cases have it already.
"""
import sys
from dataclasses import dataclass, field, replace
from functools import cached_property
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
from manifold3d import Manifold

import flexure
from full_case import Tool, make, union
from full_case_draw import BOX, INK, LATCH, render
from grid_case import check_halves, check_rims
from hinge_draw import LID
from hinge_flats import Check, show
from hinge_latch_test import HingeLatchTest, picture
from hinge_shapes import box, turn
from latch_catch import CatchLatch
from latch_test import LatchTest, catching

OUT = Path(__file__).parent / "case" / "next_test"


@dataclass(frozen=True)
class NextTest(flexure.FlexCase, HingeLatchTest):
    """Settings in mm."""
    latch: CatchLatch = field(default_factory=LatchTest)
    # Where the middles of the pockets are. The large one only fits between the hinges, and takes a corner off the
    # lid's walls around them.
    sockets: tuple[tuple[str, float, float], ...] = (("15mm socket", 0.0, 22.4), ("10mm socket", 21.0, 20.5))
    # The finger on the left side, in a recess that shows all of it.
    side_y: float = 20.0
    side_deep: float = 2.9          # its foot needs 2.7
    side_wide: float = 18.0         # at the back; it widens towards the outside, at 45 degrees

    @cached_property
    def tools(self) -> list[Tool]:
        """As in the layout of the case, but in other places."""
        things, out = {t.name: replace(t, label=None) for t in self.drawn.things}, []
        for name, x, y in self.sockets:
            x0, y0, x1, y1 = things[name].bounds
            out.append(self.tool(things[name].at(x + self.length / 2 - (x0 + x1) / 2, y - (y0 + y1) / 2)))
        return out

    @cached_property
    def places(self) -> dict[str, list[float]]:
        return flexure.place(self)

    @cached_property
    def side(self) -> tuple[Manifold, Manifold]:
        """The recess with a slot in its back, and the finger. All is as in a pocket and as high, but the pocket's wall is
        flat, and its floor is as low as the finger's root."""
        f, out, wide = self.finger, self.length / 2, self.side_wide / 2
        slot, finger = self.sections(flexure.Seat("side", 0, 0, 0, self.level, 0, 0))
        top = f.slot.bounds()[3] + 0.1

        def layer(x: float) -> Manifold:
            more = self.side_deep - x
            return box(x, x + 0.001, -wide - more, wide + more, f.root, top + more)
        recess = Manifold.batch_hull([layer(-1), layer(self.side_deep - 0.001)])
        there = (-out, self.side_y, self.level)
        at = (self.side_deep, 0, 0)
        return ((recess + f.solid(slot, f.gap).translate(at)).translate(there), f.solid(finger).translate(at).translate(there))

    @cached_property
    def slotted(self) -> Manifold:
        return super().slotted - self.side[0]

    @cached_property
    def springs(self) -> Manifold:
        return super().springs + self.side[1]


def putting_on(c: NextTest) -> list[Check]:
    """The latch is on the lid already when the lid goes on the hinges, and may hang down or be swung out."""
    h, rest = c.hinge, c.bottom + union([t.real for t in c.tools])
    hit, a = 0.0, 0.0
    for angle in np.arange(0, c.latch.swing, 20):
        there = turn(c.to_hinge(c.from_latch(turn(c.latch.latch, float(angle)))), h.insertion_angle)
        hit, a = max((hit, a), *(((c.from_hinge(h.along_slot(there, float(d))) ^ rest).volume(), float(angle)) for d in np.arange(0, 14, 0.5)))
    return [Check("lid goes on with the latch on it and the sockets in", hit < 0.05, f"{hit:.2f} mm3 in the way of the latch, worst at {a:g} deg")]


def on_the_side(c: NextTest) -> list[Check]:
    """The finger on the side of the case, and what its recess leaves of the rest."""
    recess, finger = c.side
    f, wall = c.finger, c.side_deep - c.length / 2
    others = union([t.void for t in c.tools] + [slot for made in c.fingers.values() for slot, _ in made] + [c.blocks[0] - c.plain[0]])
    apart = recess.min_gap(others, 6.0)
    ledge = recess.min_gap(c.plain[0] - c.fitted[0], 6.0)
    below = recess.bounding_box()[2] + c.latch.bottom_height
    gap = finger.trim_by_plane((0, 0, 1), c.level + f.root + f.fillet + 0.2).min_gap(c.slotted, 1.0)
    proud = wall - finger.trim_by_plane((0, 0, 1), c.level + 3).bounding_box()[0]
    out = (finger - c.blocks[0]).volume()
    return [Check("side finger: walls to pockets, hinges and latch", apart >= c.side_wall, f"{apart:.2f} mm"),
            Check("side finger: wall to the ledge", ledge >= 0.8, f"{ledge:.2f} mm"),
            Check("side finger: the case goes on below", below >= c.under, f"{below:.2f} mm"),
            Check("side finger: gap around it", gap >= f.gap - 0.01, f"{gap:.2f} mm"),
            Check("side finger: sticks out as in a pocket", abs(proud + f.contact[0]) < 0.01, f"{proud:.2f} mm"),
            Check("side finger: stays inside the case's outline", out < 1e-3, f"{out:.3f} mm3 outside")]


def side_picture(c: NextTest, path: Path) -> None:
    fig, axes = plt.subplots(1, 3, figsize=(24, 8), width_ratios=(1.1, 1.1, 0.6))
    parts = [(c.slotted, BOX), (c.springs, flexure.FINGER)]
    render(axes[0], "The finger on the left side", [*parts, (c.lid, LID), (c.latch_part, LATCH)], 20, -55, 900)
    render(axes[1], "From the left", parts, 0, -90, 900)
    for m, color in parts:
        for p in m.translate((0, -c.side_y, 0)).rotate((-90, 0, 0)).slice(0).to_polygons():
            axes[2].fill(*np.array(p).T, fc=color, ec=INK, lw=1)
    x = -c.length / 2
    axes[2].set(xlim=(x - 1, x + 11), ylim=(-31, 1), aspect="equal", title="Cut through the middle of it")
    axes[2].axis("off")
    fig.tight_layout()
    fig.savefig(path, dpi=70)
    plt.close(fig)


def main() -> None:
    OUT.mkdir(parents=True, exist_ok=True)
    if sys.argv[1:] == ["draw"]:
        picture(NextTest(), OUT)
        flexure.picture(NextTest(), OUT / "fingers.png")
        side_picture(NextTest(), OUT / "side.png")
        return
    settings = {k: float(v) for k, v in (a.split("=") for a in sys.argv[1:])}
    case = replace(NextTest(), **settings)      # type: ignore[arg-type]
    make(case, OUT)
    if not show([*check_halves(case), *check_rims(case, 0.8), *catching(case.latch), *flexure.check(case), *putting_on(case), *on_the_side(case)]):
        raise SystemExit("some checks failed")


if __name__ == "__main__":
    main()
