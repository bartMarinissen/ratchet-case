"""The next test print: a small case that collects what is on trial. What is tested, and how: NEXT_TEST.md.

  uv run --all-groups next_test.py              build, check and export to case/next_test/
  uv run --all-groups next_test.py length=80    the same with other settings
  uv run --all-groups next_test.py draw         a picture of it: test.png

It is the small case of hinge_latch_test.py, so it follows the case of grid_case.py: hinges, air between the halves,
shadow line, heights and round edges. Only what is on trial is different, and is set here:

1. The latch of latch_test.py.
"""
import sys
from dataclasses import dataclass, field, replace
from pathlib import Path

from full_case import make
from grid_case import check_halves
from hinge_flats import show
from hinge_latch_test import HingeLatchTest, picture
from latch_catch import CatchLatch
from latch_test import LatchTest, catching

OUT = Path(__file__).parent / "case" / "next_test"


@dataclass(frozen=True)
class NextTest(HingeLatchTest):
    """Settings in mm."""
    latch: CatchLatch = field(default_factory=LatchTest)


def main() -> None:
    OUT.mkdir(parents=True, exist_ok=True)
    if sys.argv[1:] == ["draw"]:
        picture(NextTest(), OUT)
        return
    settings = {k: float(v) for k, v in (a.split("=") for a in sys.argv[1:])}
    case = replace(NextTest(), **settings)      # type: ignore[arg-type]
    make(case, OUT)
    if not show([*check_halves(case), *catching(case.latch)]):
        raise SystemExit("some checks failed")


if __name__ == "__main__":
    main()
