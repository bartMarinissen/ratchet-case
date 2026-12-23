"""Drawings of the latch with flexing ears: parts.png and working.png.

  uv run latch_flex_draw.py
"""
from types import SimpleNamespace
from typing import Any

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
from manifold3d import CrossSection, Manifold

from hinge_behind import cut
from hinge_behind_draw import from_behind
from hinge_draw import BOTTOM, LID, draw
from hinge_shapes import go, turn
from latch_flex import OUT, FlexLatch

FLANGE = "#f6c08a"


def view(ax: Any, title: str, scale: float, latch: Manifold = Manifold(), lid: Manifold = Manifold()) -> None:
    size = (scale, scale, scale)
    from_behind(ax, SimpleNamespace(bottom=latch.scale(size), lid=lid.scale(size), wall_y=4), size=1100)  # type: ignore[arg-type]
    ax.set_title(title, fontsize=14)


def along(ax: Any, l: FlexLatch, dist: float, flexed: float, title: str) -> None:
    """Through the axis and along the slot, seen square to it: one end, from the latch."""
    def flat(m: Manifold) -> CrossSection:
        # The slot runs to the rear on the closed latch, so this cut is level.
        return m.slice(0.0)
    lid = go(turn(l.lid, -l.insertion_angle), dist, l.way_off + 180 + l.insertion_angle)
    draw(ax, flat(lid), LID)
    draw(ax, flat(l.pieces[1]), BOTTOM)
    draw(ax, flat(l.bent(flexed)), "#7d8a99")
    ax.set(aspect="equal", xlim=(9, 25), ylim=(-5, 10))
    ax.set_title(title, fontsize=13)
    ax.axis("off")


def flange(ax: Any, l: FlexLatch, angle: float, title: str) -> None:
    """Across the axis, just inside the ear's inner face: where ear meets flange, it is blocked."""
    x = l.x_in + 0.3
    ear = cut(turn(l.latch, angle), x)
    blade = cut(l.flanges.translate((0.6, 0, 0)), x)
    draw(ax, cut(l.block - l.solid(l.pocket, l.width / 2), x), LID)
    draw(ax, ear, "#7d8a99")
    draw(ax, blade, FLANGE)
    touch = ear ^ blade
    if touch.area() > 0.05:
        draw(ax, touch, "#d62828")
    ax.set(aspect="equal", xlim=(-12, 11), ylim=(-13, 9))
    ax.set_title(title, fontsize=13)
    ax.axis("off")


def main() -> None:
    OUT.mkdir(parents=True, exist_ok=True)
    l = FlexLatch()
    fig, axs = plt.subplots(2, 2, figsize=(14, 13))
    up = l.latch.translate((0, 0, 7))
    end = l.latch.trim_by_plane((1, 0, 0), 6).translate((-13, 0, 7))
    view(axs[0, 0], "Latch from the front: the two slits", 0.7, up.rotate((0, 0, 180)))
    view(axs[0, 1], "Latch from behind", 0.7, up)
    view(axs[1, 0], "One ear from behind: hollow, slot, slit and dip", 1.0, end.rotate((0, 0, 15)))
    under = l.lid.trim_by_plane((1, 0, 0), 4).translate((-14, 0, 0)).rotate((180, 0, 0)).translate((0, 0, 3))
    view(axs[1, 1], "Lid upside down, one end: cone and flange", 1.1, lid=under.rotate((0, 0, 15)))
    fig.tight_layout()
    fig.savefig(OUT / "parts.png", dpi=110)

    fig, axs = plt.subplots(2, 4, figsize=(20, 11))
    for ax, dist in zip(axs[0], (5.0, 2.0, 1.0, 0.0)):
        by = l.needs(dist)
        along(ax, l, dist, by, f"{dist:g} mm from home: ear pushed in {by:.1f} mm" if dist else "home, still at -45°: ear sprung back")
    for ax, angle, name in zip(axs[1], (l.insertion_angle, 0.0, 60.0, l.swing), ("going on", "closed", "60°", "against the stop")):
        flange(ax, l, angle, f"{name}: ear can move {l.allows(angle):.1f} mm\nblocking area {l.blocking(angle):.1f} mm²")
    fig.suptitle("Top: one end cut along the axis and slot, lid orange, ear light grey.   "
                 "Bottom: cut across the axis, just inside the ear; red is where the flange blocks it.", fontsize=14)
    fig.tight_layout()
    fig.savefig(OUT / "working.png", dpi=90)


if __name__ == "__main__":
    main()
