"""The next test print: a small case that collects what is on trial. What is tested, and how: NEXT_TEST.md.

  uv run --all-groups next_test.py              build, check and export to case/next_test/
  uv run --all-groups next_test.py length=80    the same with other settings
  uv run --all-groups next_test.py draw         pictures of it: test.png and fingers.png

It is the small case of hinge_latch_test.py, so it follows the case of grid_case.py: hinges, air between the halves,
shadow line, heights and round edges. Only what is on trial is different, and is set here:

1. The latch of latch_test.py.
2. The spring fingers of flexure.py, in a pocket for a socket of 10 mm and one of 15 mm.
"""
import sys
from dataclasses import dataclass, field, replace
from functools import cached_property
from pathlib import Path

import flexure
from full_case import Tool, make
from grid_case import check_halves, check_rims
from hinge_flats import show
from hinge_latch_test import HingeLatchTest, picture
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


def main() -> None:
    OUT.mkdir(parents=True, exist_ok=True)
    if sys.argv[1:] == ["draw"]:
        picture(NextTest(), OUT)
        flexure.picture(NextTest(), OUT / "fingers.png")
        return
    settings = {k: float(v) for k, v in (a.split("=") for a in sys.argv[1:])}
    case = replace(NextTest(), **settings)      # type: ignore[arg-type]
    make(case, OUT)
    if not show([*check_halves(case), *check_rims(case, 0.8), *catching(case.latch), *flexure.check(case)]):
        raise SystemExit("some checks failed")


if __name__ == "__main__":
    main()
