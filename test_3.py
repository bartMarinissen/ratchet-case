"""test-3: test-2 again, with fingers that come loose and a hinge that turns more easily. See TESTS.md.

  uv run --all-groups test_3.py                    build, check and export to case/test-3/; plate.3mf has all parts
  uv run --all-groups test_3.py draw               pictures of it: test.png and pockets.png

What differs from test_2.py is on trial, and is set here:

1. More room around the spring fingers, in front and at the sides. They are in the same places, with thinner walls in between.
2. Sharper cones in the hinges, so they rub at their points, near the axis, and not all over.
"""
import sys
from dataclasses import dataclass
from functools import cached_property
from pathlib import Path

import flexure
import hinge_flats
from full_case import make
from grid_case import check_halves, check_rims
from hinge_flats import Hinge
from hinge_latch_test import picture
from test_1 import plate, putting_on
from test_2 import Test2, add_cylinders, as_real, pocket_picture

OUT = Path(__file__).parent / "case" / "test-3"


@dataclass(frozen=True)
class Test3(Test2):
    """Settings in mm and degrees."""
    hinge: Hinge = Hinge(flats_overlap=0.3, cone_angle=88)      # instead of 89
    finger: flexure.Finger = flexure.Finger(gap=0.28)           # instead of 0.2

    @cached_property
    def places(self) -> dict[str, list[float]]:
        """Those of test-2."""
        return {name: [45, 135, 225, 315] for name, _, _ in self.pockets}


def main() -> None:
    OUT.mkdir(parents=True, exist_ok=True)
    case = Test3()
    if sys.argv[1:] == ["draw"]:
        picture(case, OUT)
        pocket_picture(case, OUT / "pockets.png")
        return
    if sys.argv[1:]:
        raise SystemExit("there is only draw")
    make(case, OUT)
    plate(case, OUT / "plate.3mf")
    add_cylinders(case, OUT / "plate.3mf", OUT / "plate_cylinders.3mf")
    if not show_all(case):
        raise SystemExit("some checks failed")


def show_all(case: Test3) -> bool:
    return hinge_flats.show([*as_real(case), *check_halves(case), *check_rims(case), *flexure.check(case), *putting_on(case),
                             *hinge_flats.check(case.hinge)])


if __name__ == "__main__":
    main()
