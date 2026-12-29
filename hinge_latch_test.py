"""Test print of hinge and latch together: a small, solid case with two hinges and one latch.

  uv run --all-groups hinge_latch_test.py              build, check and export to case/hinge_latch_test/
  uv run --all-groups hinge_latch_test.py length=80    the same with other settings
  uv run --all-groups hinge_latch_test.py draw         a picture of it: test.png

It is the case of grid_case.py without its middle hinge, smaller and without room for tools.
Hinges, latch, heights and round edges are the same, and so is how far the hinges are from the
ends. What is changed in those scripts changes here too.
"""
import sys
from dataclasses import dataclass, replace
from functools import cached_property
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
from manifold3d import Manifold

from flexure import Finger
from full_case import Tool, make
from full_case_draw import BOX, LATCH, render
from grid_case import GridCase
from hinge_behind import cut
from hinge_draw import LID, draw
from hinge_shapes import turn

OUT = Path(__file__).parent / "case" / "hinge_latch_test"


@dataclass(frozen=True)
class HingeLatchTest(GridCase):
    """Settings in mm."""
    length: float = 66.0        # leaves 8 mm beside the latch, for the teeth to push against
    depth: float = 40.0         # hinge and latch take 8.4 each
    finger: Finger = Finger(gap=0.2, straight=False)    # as test-1 and test-2 were printed

    @property
    def hinge_xs(self) -> list[float]:
        x = self.length / 2 - self.grid.hinge_offset - self.grid.hinge_width / 2
        return [-x, x]

    @cached_property
    def tools(self) -> list[Tool]:
        return []

    @cached_property
    def places(self) -> dict[str, list[float]]:
        return {}

    @cached_property
    def labels(self) -> Manifold:
        return Manifold()

    @cached_property
    def finger_cut(self) -> Manifold:
        return Manifold()


def picture(c: HingeLatchTest, out: Path = OUT) -> None:
    fig, axes = plt.subplots(1, 3, figsize=(24, 8))
    render(axes[0], "Closed", [(c.bottom, BOX), (c.lid, LID), (c.latch_part, LATCH)], 20, 30, 700)
    wide = c.hinge.open_angle - 1
    swung = c.opened(c.from_latch(turn(c.latch.latch, 60)), wide)
    render(axes[1], f"Lid open to {wide:g}°, latch swung out", [(c.bottom, BOX), (c.opened(c.lid, wide), LID), (swung, LATCH)], 30, 30, 700)
    x = c.hinge_xs[1] - c.hinge.x_ear - 0.5     # through an ear
    for m, color in ((c.bottom, BOX), (c.lid, LID), (c.latch_part, LATCH)):
        draw(axes[2], cut(m, x), color)
    axes[2].set_title(f"Cut at x = {x:.1f}, through an ear of a hinge", fontsize=14)
    axes[2].set_aspect("equal")
    axes[2].autoscale_view()
    fig.tight_layout()
    fig.savefig(out / "test.png", dpi=70)


def main() -> None:
    if sys.argv[1:] == ["draw"]:
        picture(HingeLatchTest())
        return
    settings = {k: float(v) for k, v in (a.split("=") for a in sys.argv[1:])}
    make(replace(HingeLatchTest(), **settings), OUT)    # type: ignore[arg-type]


if __name__ == "__main__":
    main()
