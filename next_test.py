"""The next test print: a small case that collects what is on trial. What is tested, and how: NEXT_TEST.md.

  uv run --all-groups next_test.py              build, check and export to case/next_test/
  uv run --all-groups next_test.py length=80    the same with other settings
  uv run --all-groups next_test.py draw         pictures of it: test.png and fingers.png

It is the small case of hinge_latch_test.py, so it follows the case of grid_case.py: hinges, air between the halves,
shadow line, heights and round edges. Only what is on trial is different, and is set here:

1. The latch of latch_test.py.
2. The spring fingers of flexure.py, in a pocket for a socket of 10 mm and one of 15 mm.
3. The hinge of hinge_flats.py. That one is not set here: it is new, but the cases have it already.
"""
import sys
from dataclasses import dataclass, field, replace
from functools import cached_property
from pathlib import Path

import numpy as np

import flexure
from full_case import Tool, make, union
from grid_case import check_halves, check_rims
from hinge_flats import Check, show
from hinge_latch_test import HingeLatchTest, picture
from hinge_shapes import turn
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


def putting_on(c: NextTest) -> list[Check]:
    """The latch is on the lid already when the lid goes on the hinges, and may hang down or be swung out."""
    h, rest = c.hinge, c.bottom + union([t.real for t in c.tools])
    hit, a = 0.0, 0.0
    for angle in np.arange(0, c.latch.swing, 20):
        there = turn(c.to_hinge(c.from_latch(turn(c.latch.latch, float(angle)))), h.insertion_angle)
        hit, a = max((hit, a), *(((c.from_hinge(h.along_slot(there, float(d))) ^ rest).volume(), float(angle)) for d in np.arange(0, 14, 0.5)))
    return [Check("lid goes on with the latch on it and the sockets in", hit < 0.05, f"{hit:.2f} mm3 in the way of the latch, worst at {a:g} deg")]


def main() -> None:
    OUT.mkdir(parents=True, exist_ok=True)
    if sys.argv[1:] == ["draw"]:
        picture(NextTest(), OUT)
        flexure.picture(NextTest(), OUT / "fingers.png")
        return
    settings = {k: float(v) for k, v in (a.split("=") for a in sys.argv[1:])}
    case = replace(NextTest(), **settings)      # type: ignore[arg-type]
    make(case, OUT)
    if not show([*check_halves(case), *check_rims(case, 0.8), *catching(case.latch), *flexure.check(case), *putting_on(case)]):
        raise SystemExit("some checks failed")


if __name__ == "__main__":
    main()
