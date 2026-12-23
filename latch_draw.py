"""Drawing of how the latch attaches to the lid, for several insertion angles: angles.png.

  uv run latch_draw.py
"""
from types import SimpleNamespace
from typing import Any

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
from manifold3d import CrossSection, Manifold

from hinge_behind import cut
from hinge_behind_draw import from_behind
from hinge_draw import BOTTOM, LID, pair
from hinge_shapes import go, turn
from latch import OUT, Latch, opening

ANGLES = (45, 60, 75, 90)


def section(ax: Any, l: Latch, angle: float, down: float, title: str) -> None:
    """Just inside the end of the latch, where cone and slot are widest. Front to the left."""
    x = l.width / 2 - l.snap.side_gap - 0.03
    pair(ax, cut(go(turn(l.latch, angle), down, -90), x), cut(l.lid, x))
    ax.set(aspect="equal", xlim=(-19, 9), ylim=(-15, 9))
    ax.set_title(title, fontsize=13)
    ax.axis("off")


def corner(ax: Any, l: Latch) -> None:
    """One end, from the front and above."""
    def near(m: Manifold) -> Manifold:
        return m.trim_by_plane((1, 0, 0), l.width / 2 - 14).translate((-l.width / 2 + 4, 0, 3)).rotate((0, 0, 180))
    from_behind(ax, SimpleNamespace(bottom=near(l.latch), lid=near(l.lid), wall_y=l.snap.radius))  # type: ignore[arg-type]
    ax.set_title(f"closed, one end from the front\nopening {opening(l):.1f} mm above the axis", fontsize=13)


def along(ax: Any, l: Latch) -> None:
    """Level cut through the axis, seen from below, front at the bottom."""
    for m, colour in ((l.lid, LID), (turn(l.latch, 0), BOTTOM)):
        level: CrossSection = m.slice(0.0)
        for p in level.to_polygons():
            hole = CrossSection([p]).area() <= 0
            ax.fill(p[:, 0], p[:, 1], fc="white" if hole else colour, ec="#222222", lw=0.8)
    ax.set(aspect="equal")
    ax.set_title("Cut level through the axis, 90° version: orange lid with the two cones, grey latch", fontsize=13)
    ax.axis("off")


def main() -> None:
    OUT.mkdir(parents=True, exist_ok=True)
    fig = plt.figure(figsize=(17, 17))
    grid = fig.add_gridspec(4, 4, height_ratios=(1, 1, 1, 0.55))
    for i, angle in enumerate(ANGLES):
        l = Latch(insertion_angle=angle, swing=angle + 5)
        section(fig.add_subplot(grid[0, i]), l, angle, 7.5, f"{angle}°: going on")
        section(fig.add_subplot(grid[1, i]), l, 0, 0, "closed")
        corner(fig.add_subplot(grid[2, i]), l)
    along(fig.add_subplot(grid[3, :]), Latch())
    fig.tight_layout()
    fig.savefig(OUT / "angles.png", dpi=100)


if __name__ == "__main__":
    main()
