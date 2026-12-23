"""Drawing of how the latch attaches to the lid, cut from the model: latch.png.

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
from latch import OUT, Latch, hold


def section(ax: Any, l: Latch, angle: float, down: float, title: str) -> None:
    """Just inside the end of the latch, where cone and slot are widest. Front to the left."""
    x = l.width / 2 - l.snap.side_gap - 0.03
    pair(ax, cut(go(turn(l.latch, angle), down, l.way_off), x), cut(l.lid, x))
    ax.set(aspect="equal", xlim=(-19, 11), ylim=(-19, 15))
    ax.set_title(title, fontsize=13)
    ax.axis("off")


def corner(ax: Any, l: Latch, angle: float) -> None:
    """One end, from the front and above."""
    def near(m: Manifold) -> Manifold:
        return m.trim_by_plane((1, 0, 0), l.width / 2 - 14).translate((-l.width / 2 + 4, 0, 1)).rotate((0, 0, 180))
    from_behind(ax, SimpleNamespace(bottom=near(turn(l.latch, angle)), lid=near(l.lid), wall_y=l.snap.radius))  # type: ignore[arg-type]
    ax.set_title(f"one end from the front, {'open' if angle else 'closed'}", fontsize=13)


def along(ax: Any, l: Latch) -> None:
    """Level cut through the axis, seen from below, front at the bottom."""
    for m, colour in ((l.lid, LID), (turn(l.latch, 0), BOTTOM)):
        level: CrossSection = m.slice(0.0)
        for p in level.to_polygons():
            hole = CrossSection([p]).area() <= 0
            ax.fill(p[:, 0], p[:, 1], fc="white" if hole else colour, ec="#222222", lw=0.8)
    ax.set(aspect="equal")
    ax.set_title("Cut level through the axis, closed: orange lid with the two cones, grey latch", fontsize=13)
    ax.axis("off")


def main() -> None:
    OUT.mkdir(parents=True, exist_ok=True)
    l = Latch()
    fig = plt.figure(figsize=(21, 11))
    grid = fig.add_gridspec(2, 5)
    section(fig.add_subplot(grid[0, 0]), l, l.insertion_angle, 8, f"going on at {l.insertion_angle:g}°\nlid open or loose")
    for col, (angle, name) in enumerate(((l.insertion_angle, "fully on"), (0, "closed"), (60, "60°"), (l.swing, f"{l.swing:g}°, against the stop")), 1):
        held = hold(l, angle)
        section(fig.add_subplot(grid[0, col]), l, angle, 0,
                f"{name}\nhold {f'{held:.1f}' if held < 9 else 'over 4'} mm")
    corner(fig.add_subplot(grid[1, 0]), l, 0)
    corner(fig.add_subplot(grid[1, 1]), l, l.swing)
    along(fig.add_subplot(grid[1, 2:4]), l)
    fig.tight_layout()
    fig.savefig(OUT / "latch.png", dpi=100)


if __name__ == "__main__":
    main()
