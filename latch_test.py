"""Test print of the latch alone, to get a positive lock on the post: three parts.

  uv run latch_test.py               build, check and export to case/latch_test/
  uv run latch_test.py click=0.3     the same with other settings
  uv run latch_test.py draw          a picture of it: test.png
  uv run latch_test.py options       latches with other prongs, that fit the same bottom and lid: options/

The latch of latch_catch.py with changes that are on trial, so they are set here and not there:
the cases keep the old latch until this one is confirmed. The teeth have a bit of room in
their notches: what holds the latch shut is the balls on the post.

Without a hinge nothing would keep the lid in place, so two pegs on the bottom do.
"""
import sys
from concurrent.futures import ProcessPoolExecutor
from dataclasses import dataclass, replace
from functools import cached_property
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from manifold3d import CrossSection, Manifold

from hinge_behind import cut
from hinge_draw import LID, draw
from hinge_flats import Check, show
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
    leg: float = 7.0                # was 5.0. As thick as the ears, so the slits are straight and the lid stays the same
    flex: float = 0.6               # was 0.8, so that the thicker legs are not strained more
    length: float = 29.5            # was 25.5; to where the rounding below the front of the case starts
    nail: float = 2.2               # was 1.2; the 2.5 mm that is left is round. More would thin the wall below the post
    scallop: float = 2.0            # was none
    scallop_width: float = 20.0
    click: float = 0.4              # was 0.25; the dimples in the post are as much deeper
    # The post is long, for less strain in the prongs. Its lower tip is level with the ends of the ear slits.
    corner_high: float = -6.15      # was -5.15, lower for the slope on the post's top
    corner_low: float = -18.82      # was -16.35
    slit_depth: float = 20.55       # was 19.55
    post_top: bool = True           # was False
    post_bevel: bool = True         # was False: the balls slide down it and push the latch open
    proud: float = 0.3              # was -0.3
    tooth_z: float = -12.485        # was -21.25: level with the middle of the post
    preload: float = -0.2           # room below the teeth, instead of 0.05 overlap
    tooth_gap: float = 0.25         # was 0.15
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


def catching(l: CatchLatch) -> list[Check]:
    """How far the prongs bend while the latch closes, or opens."""
    ways = np.arange(0, 6, 0.25)
    z = l.ball_at[2]
    bends = []
    for way in ways:
        ball = turn(l.balls, float(np.degrees(way / -z))).trim_by_plane((1, 0, 0), 0)
        steps = np.arange(0, 0.8, 0.01)
        bends.append(next(float(d) for d in steps if (ball.translate((float(d), 0, 0)) ^ l.bottom).volume() < 1e-3))
    most, start = max(bends), float(ways[np.array(bends) > 0.02].max())
    # Where the ball has rolled over the crest so far that the slope beats friction.
    free = next(i for i in range(int(np.argmax(bends)), len(ways) - 1) if bends[i] - bends[i + 1] > 0.3 * 0.25)
    return [Check("balls lock on the post", most > 0.3 and bends[0] < 0.02,
                  "prongs bend " + ", ".join(f"{b:.2f} at {w:g}" for w, b in zip(ways, bends) if w <= start + 0.25) + " mm from closed"),
            Check("latch springs open past the crest", bends[free] > 0.5 * most,
                  f"by itself from {ways[free]:.2f} mm from closed on, with friction of 0.3; the prongs are still bent {bends[free]:.2f} mm there")]


# Not chosen, but kept. Their rounder corners relieve the corners, but strain the prongs more at the ball.
OPTIONS: dict[str, dict[str, float]] = {
    "round": {"prong_bend": 2.4},                           # instead of 1.6
    "round_long_ends": {"prong_bend": 2.4, "prong_ends": 5.5},                      # instead of 4.0
    "round_wide": {"prong_bend": 2.4, "prong": 1.0},                                # instead of 0.8
    "round_long_ends_wide": {"prong_bend": 2.4, "prong_ends": 5.5, "prong": 1.0},
}


def checks(l: LatchTest) -> list[Check]:
    out = check(l)
    out += catching(l)
    room = l.lid.min_gap(l.pegs(0).trim_by_plane((0, 0, 1), 0.02 - l.axis_height), 1.0)
    out.append(Check("pegs fit the lid", room > l.peg_gap - 0.02, f"{room:.2f} mm of room"))
    wall = l.scoop.min_gap(l.bar(l.post_gap, -6, 9) ^ box(-20, 20, -l.snap.radius, l.rear, -40, 0), 9)
    out.append(Check("wall between scallop and post", wall > 1, f"{wall:.2f} mm"))
    return out


def picture(l: LatchTest) -> None:
    fig = plt.figure(figsize=(24, 15))
    grid = fig.add_gridspec(2, 3, left=0.01, right=0.99, top=0.95, bottom=0.02)
    fronts = [fig.add_subplot(grid[0, i]) for i in (0, 1)]
    side = fig.add_subplot(grid[0, 2])
    first = CatchLatch(bottom_height=l.bottom_height, lid_height=l.lid_height)
    for ax, one, name in zip(fronts, (first, l), ("Before", "Now")):
        for m, color in ((one.bottom, BOX), (one.lid, LID), (one.latch, LATCH)):
            draw(ax, m.rotate((90, 0, 0)).slice(0.4 - one.snap.radius).mirror((0, 1)), color)
        ax.set_title(f"{name}: legs {one.leg:g} mm, ears {one.ear:g} mm", fontsize=14)
    old = CatchLatch()
    for up, one in ((0.0, l), (10.0, old)):
        z = one.ball_at[2]
        for m, color in ((one.bottom, BOX), (one.latch, LATCH)):
            part = m ^ box(-8, 8, -9, 4, z - 1, z + 1)
            draw(side, part.slice(z).translate((0, up)), color)
    side.text(0, 1.9, "now", ha="center", fontsize=14)
    side.text(0, 11.9, "before", ha="center", fontsize=14)
    side.set_title("Post, prongs and balls from above, front at the bottom", fontsize=14)
    for ax in (*fronts, side):
        ax.set_aspect("equal")
        ax.autoscale_view()
        ax.axis("off")
    view(fig.add_subplot(grid[1, 0]), "Closed, without the lid", 0.5, l.latch.rotate((0, 0, 180)).translate((0, 0, 14)), l.bottom.rotate((0, 0, 180)).translate((0, 0, 14)))
    view(fig.add_subplot(grid[1, 1]), "From behind", 0.54, l.latch.translate((0, 0, 11)))
    edge = fig.add_subplot(grid[1, 2])
    for right, x, name in ((0.0, l.scallop_width / 2 + 2, "beside the scallop"), (9.0, 0.0, "in the middle of it")):
        section = cut(l.latch, x) ^ CrossSection.square((20, 9.5)).translate((-10, -l.length - 1))
        draw(edge, section.translate((right, 0)), LATCH)
        edge.text(right + l.rear - l.plate / 2, -l.length - 1, name, ha="center", fontsize=13)
    edge.set(aspect="equal", xlim=(-5, 11), ylim=(-l.length - 1.5, -l.length + 9))
    edge.set_title("Lower edge from the side, front to the left", fontsize=14)
    edge.axis("off")
    fig.savefig(OUT / "test.png", dpi=70)


def option(name: str) -> list[Check]:
    l, chosen = LatchTest(**OPTIONS[name]), LatchTest()       # type: ignore[arg-type]
    export(l.latch.rotate((90, 0, 0)), OUT / "options" / f"latch_{name}.stl")
    other = (l.bottom - chosen.bottom).volume() + (chosen.bottom - l.bottom).volume()
    return [*checks(l), Check("fits the same bottom", other < 1e-3, f"{other:.3f} mm3 of difference")]


def main() -> None:
    (OUT / "options").mkdir(parents=True, exist_ok=True)
    if sys.argv[1:] == ["draw"]:
        picture(LatchTest())
        return
    if sys.argv[1:] == ["options"]:
        good = True
        with ProcessPoolExecutor(4) as pool:
            for name, found in zip(OPTIONS, pool.map(option, OPTIONS)):
                print(f"\n{name}")
                good = show(found) and good
    else:
        l = LatchTest(**{k: float(v) for k, v in (a.split("=") for a in sys.argv[1:])})     # type: ignore[arg-type]
        export(l.lid.rotate((180, 0, 0)), OUT / "lid.stl")
        export(l.bottom, OUT / "bottom.stl")
        export(l.latch.rotate((90, 0, 0)), OUT / "latch.stl")
        good = show(checks(l))
    if not good:
        raise SystemExit("some checks failed")


if __name__ == "__main__":
    main()
