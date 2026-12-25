"""Test print of the latch alone, to get a positive lock on the post: three parts and a spare latch.

  uv run latch_test.py               build, check and export to case/latch_test/
  uv run latch_test.py click=0.3     the same with other settings
  uv run latch_test.py draw          a picture of it: test.png

The latch of latch_catch.py with changes that are on trial, so they are set here and not there:
the cases keep the old latch until this one is confirmed. The teeth sit loosely in their
notches, for this test only: what holds the latch shut is then the balls on the post.

Without a hinge nothing would keep the lid in place, so two pegs on the bottom do.
latch_firm.stl has balls that stick out further, for the same bottom.
"""
import sys
from dataclasses import dataclass, replace
from functools import cached_property
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from manifold3d import Manifold

from hinge_behind import cut
from hinge_draw import LID, draw
from hinge_flats import Check, overhang, show
from hinge_shapes import both, box, export, turn
from latch_catch import CatchLatch, check
from latch_flex_draw import view

OUT = Path(__file__).parent / "case" / "latch_test"
BOX, LATCH = "#c9ccd3", "#7d8a99"


@dataclass(frozen=True)
class LatchTest(CatchLatch):
    """Settings in mm, besides those of CatchLatch."""
    bottom_height: float = 30       # as in grid_case.py
    lid_height: float = 13
    # On trial.
    leg: float = 6.0                # was 5.0
    slit_bend: float = 3.5          # was 4.0; the slits jog less, so there is less room for the bends
    nail: float = 2.2               # was 1.2
    scallop: float = 0.8            # was none
    ball_back: float = 1.0          # was 0
    # For this test only.
    preload: float = -0.3           # room below the teeth, instead of 0.05 overlap
    tooth_gap: float = 0.35         # was 0.15
    # The test pieces.
    behind: float = 15.0            # they reach this far behind the axis
    peg: float = 5.0                # diameter
    peg_high: float = 5.0
    peg_x: float = 22.0
    peg_gap: float = 0.15           # around the pegs

    @property
    def peg_y(self) -> float:
        return self.behind - self.peg / 2 - 2.5

    def pegs(self, grow: float) -> Manifold:
        r, c = self.peg / 2 + grow, 1.0
        high = self.peg_high + 2 * grow
        one = Manifold.cylinder(high - c + 1, r, r, 96).translate((0, 0, -1)) + Manifold.cylinder(c, r, r - c, 96).translate((0, 0, high - c))
        return both(one.translate((self.peg_x, self.peg_y, -self.axis_height)))

    @cached_property
    def block(self) -> Manifold:
        w = self.width / 2 + self.side_wall
        return box(-w, w, -self.snap.radius, self.behind, -self.axis_height, self.lid_height - self.axis_height)

    @cached_property
    def shell(self) -> Manifold:
        return super().shell - self.pegs(self.peg_gap)

    @cached_property
    def bottom(self) -> Manifold:
        return super().bottom + self.pegs(0)


def firm(l: LatchTest) -> LatchTest:
    """Its balls do not fit the dimples all the way, so its prongs stay bent a bit when closed."""
    return replace(l, click=l.click + 0.15)


def catching(l: LatchTest, latch: LatchTest, name: str) -> Check:
    """How far the prongs bend while the latch closes on the bottom of l."""
    ways = np.arange(0, 6, 0.25)
    x, _, z = l.ball_at
    bends = []
    for way in ways:
        ball = turn(latch.balls, float(np.degrees(way / -z))).trim_by_plane((1, 0, 0), 0)
        steps = np.arange(0, 0.8, 0.01)
        bends.append(next(float(d) for d in steps if (ball.translate((float(d), 0, 0)) ^ l.bottom).volume() < 1e-3))
    most, start = max(bends), float(ways[np.array(bends) > 0.02].max())
    full = ways[np.array(bends) > most - 0.02]
    return Check(f"{name}: balls lock on the post", most - bends[0] > 0.2,
                 f"prongs bend {most:.2f} mm, from {start:.2f} mm before closed, most from {full.max():.2f} to {full.min():.2f}; {bends[0]:.2f} when closed")


def checks(l: LatchTest) -> list[Check]:
    out = check(l)
    out += [catching(l, l, "latch"), catching(l, firm(l), "firm latch")]
    other = firm(l).latch
    out.append(Check("firm latch is one solid", len(other.decompose()) == 1, f"{other.volume() / 1000:.1f} cm3"))
    room = l.lid.min_gap(l.pegs(0).trim_by_plane((0, 0, 1), 0.02 - l.axis_height), 1.0)
    out.append(Check("pegs fit the lid", room > l.peg_gap - 0.02, f"{room:.2f} mm of room"))
    lip = l.plate - l.nail - l.scallop * 2 ** 0.5
    out.append(Check("lower edge thick enough at the scallop", lip > 1.2, f"{lip:.2f} mm"))
    steep = overhang(other.rotate((90, 0, 0)), l.edge + 1)
    out.append(Check("firm latch prints without support", steep < 0.1, f"{steep:.2f} mm2 leans more than {l.edge:g} deg"))
    return out


def picture(l: LatchTest) -> None:
    fig = plt.figure(figsize=(25, 8))
    grid = fig.add_gridspec(1, 4, width_ratios=(1.5, 1, 1.4, 1.4), left=0.01, right=0.99, top=0.9, bottom=0.02)
    front, side = fig.add_subplot(grid[0]), fig.add_subplot(grid[1])
    for m, color in ((l.bottom, BOX), (l.lid, LID), (l.latch, LATCH)):
        draw(front, m.rotate((90, 0, 0)).slice(l.front + 0.1).mirror((0, 1)), color)
    z = l.ball_at[2]
    old = replace(l, ball_back=0.0)
    for up, one in ((0.0, l), (9.0, old)):
        for m, color in ((one.bottom, BOX), (one.latch, LATCH)):
            part = m ^ box(-8, 8, -9, 5, z - 1, z + 1)
            draw(side, part.slice(z).translate((0, up)), color)
    side.text(0, 1.9, "now", ha="center", fontsize=14)
    side.text(0, 10.9, "before", ha="center", fontsize=14)
    front.set_title("Closed, just behind the front", fontsize=14)
    side.set_title("Post, prongs and balls from above, front at the bottom", fontsize=14)
    for ax in (front, side):
        ax.set_aspect("equal")
        ax.autoscale_view()
        ax.axis("off")
    view(fig.add_subplot(grid[2]), "The latch, from the front", 0.54, l.latch.rotate((0, 0, 180)).translate((0, 0, 11)))
    view(fig.add_subplot(grid[3]), "Its rear, as it lies on the bed: deeper bevel, scallop", 0.54, l.latch.rotate((90, 0, 0)).rotate((0, 0, 180)))
    fig.savefig(OUT / "test.png", dpi=70)


def main() -> None:
    OUT.mkdir(parents=True, exist_ok=True)
    if sys.argv[1:] == ["draw"]:
        picture(LatchTest())
        return
    l = LatchTest(**{k: float(v) for k, v in (a.split("=") for a in sys.argv[1:])})     # type: ignore[arg-type]
    export(l.lid.rotate((180, 0, 0)), OUT / "lid.stl")
    export(l.bottom, OUT / "bottom.stl")
    export(l.latch.rotate((90, 0, 0)), OUT / "latch.stl")
    export(firm(l).latch.rotate((90, 0, 0)), OUT / "latch_firm.stl")
    if not show(checks(l)):
        raise SystemExit("some checks failed")


if __name__ == "__main__":
    main()
