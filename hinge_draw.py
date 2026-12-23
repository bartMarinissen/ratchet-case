"""Drawings of the hinge, cut from the model: hinge.png.

  uv run hinge_draw.py
  uv run hinge_draw.py rim=1.0       draws another version, as custom.png
"""
import sys
from typing import Any

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from manifold3d import CrossSection, Manifold
from matplotlib.patches import PathPatch
from matplotlib.path import Path

from hinge_flats import OUT, Hinge, flats_blocked, one_hinge, points_blocked
from hinge_shapes import turn

BOTTOM, LID, CLASH, INK = "#5b6673", "#e8923f", "#d62828", "#222222"


def side(m: Manifold, x: float) -> CrossSection:
    """Cut across the axis: rear to the right, up is up."""
    return m.translate((-x, 0, 0)).rotate((0, -90, 0)).rotate((0, 0, -90)).slice(0.0)


def draw(ax: Any, cut: CrossSection, colour: str) -> None:
    points: list[Any] = []
    codes: list[Any] = []
    for p in cut.to_polygons():
        points += [*p, p[0]]
        codes += [Path.MOVETO] + [Path.LINETO] * (len(p) - 1) + [Path.CLOSEPOLY]
    if points:
        ax.add_patch(PathPatch(Path(points, codes), fc=colour, ec="k", lw=0.9))


def pair(ax: Any, bottom: CrossSection, lid: CrossSection) -> None:
    draw(ax, bottom, BOTTOM)
    draw(ax, lid, LID)
    draw(ax, bottom ^ lid, CLASH)


def width(ax: Any, half: float, y: float, text: str, above: bool = True) -> None:
    ax.annotate("", (-half, y), (half, y), arrowprops=dict(arrowstyle="<->", color=INK, lw=1.6, shrinkA=0, shrinkB=0))
    ax.text(0, y + (0.12 if above else -0.12), text, ha="center", va="bottom" if above else "top", fontsize=13)


def note(ax: Any, text: str, to: tuple[float, float], at: tuple[float, float]) -> None:
    ax.annotate(text, to, at, fontsize=13, ha="center", va="center", arrowprops=dict(arrowstyle="-", color=INK),
                bbox=dict(fc="white", ec="none", alpha=0.9, pad=1.5))


def picture(h: Hinge, name: str) -> None:
    fig, grid = plt.subplots(2, 4, figsize=(26, 13.5))
    r, inside = h.radius, h.x_ear + 0.03
    up = h.way_out - 90     # turns the slot straight up

    for ax, angle, out, title in (
            (grid[0, 0], h.insertion_angle, r * 0.9, f"Going in, lid at {h.insertion_angle:g}°"),
            (grid[0, 1], 0.0, 0.0, "Closed"),
            (grid[0, 2], h.open_angle - 0.5, 0.0, f"Fully open, {h.open_angle:g}°")):
        pair(ax, side(h.bottom, inside), side(h.along_slot(turn(h.lid, angle), out), inside))
        ax.set_xlim(-2.4 * r, 2.8 * r)
        ax.set_ylim(-2.1 * r, 3.1 * r)
        ax.set_title(title, fontsize=17)
        ax.set_xlabel("front  ←  mm  →  rear", fontsize=12)

    ax, high = grid[0, 3], 2.05 * r
    cone = turn(turn(h.cones, h.insertion_angle), up)
    draw(ax, side(turn(h.ears, up), inside), BOTTOM)
    draw(ax, side(cone.translate((0, 0, high)), inside), LID)
    tall = float(np.sqrt(h.cone_r ** 2 - h.half_flats(h.cone_r) ** 2))
    rim = float(np.sqrt(r ** 2 - h.half_slot(r) ** 2))
    width(ax, h.half_flats(tall), high + h.cone_r + 0.25, f"cone, back edge {2 * h.half_flats(tall):.2f}")
    width(ax, h.half_flats(-tall), high - h.cone_r - 0.2, f"cone, front edge {2 * h.half_flats(-tall):.2f}", False)
    note(ax, f"slot at the rim\n{2 * h.half_slot(rim):.2f}", (h.half_slot(rim), rim), (1.5 * r, 1.35 * r))
    note(ax, f"slot at the hollow\n{2 * h.half_slot(h.slot_mouth):.2f}", (-h.half_slot(h.slot_mouth), h.slot_mouth),
         (-1.5 * r, 1.35 * r))
    width(ax, h.hollow_r * (1 - h.side_gap / h.depth), 0, f"hollow {2 * h.hollow_r:.1f}")
    ax.set_xlim(-2.2 * r, 2.2 * r)
    ax.set_ylim(-1.2 * r, 3.2 * r)
    ax.set_title("The flats, slot turned upright", fontsize=17)

    home = turn(h.lid, h.insertion_angle)
    for ax, about, title in ((grid[1, 0], -90.0, "Along the axis, in line with the slot"),
                             (grid[1, 1], 0.0, "Along the axis, across the slot")):
        cuts = [turn(m, up).rotate((about, 0, 0)).slice(0.0) for m in (h.bottom, home)]
        pair(ax, *cuts)
        ax.set_xlim(-h.x_end - 1.5, h.x_end + 1.5)
        ax.set_ylim(-1.6 * r, 1.6 * r)
        ax.set_title(title, fontsize=17)

    ax = grid[1, 2]
    u = np.linspace(0, r, 50)
    room = -h.points_overlap / 2 + h.points_overlap / 2 / h.points_travel * u
    ax.plot(u, room, color=BOTTOM, lw=3)
    ax.fill_between(u, room, -1, color=BOTTOM, alpha=0.25)
    ax.axhline(0, color=LID, lw=2.5, ls="--")
    ax.text(r * 0.98, 0.002, "path of the point", ha="left", va="bottom", fontsize=13, color="#b5651d")
    ax.set_xlim(r, 0)
    ax.set_ylim(-0.1, 0.1)
    ax.set_title("Groove for one point: room beside it", fontsize=17)
    ax.set_xlabel("distance from home, mm (goes in left to right)", fontsize=12)
    ax.set_ylabel("room, mm (below 0: squeeze)", fontsize=12)

    ax = grid[1, 3]
    dist = np.r_[0, 0.02, 0.05, 0.08, 0.1, 0.15, np.arange(0.2, h.diameter * 0.65, 0.2)]
    flats = [flats_blocked(h, h.insertion_angle, float(d)) for d in dist]
    points = [points_blocked(h, float(d)) for d in dist]
    ax.plot(dist, flats, color=BOTTOM, lw=3, label="flats")
    ax.plot(dist, points, color=LID, lw=3, label="points")
    ax.set_xlim(dist[-1], -0.2)
    ax.set_ylim(0, 1.25 * max(*flats, *points, 0.05))
    ax.legend(fontsize=14, loc="upper left")
    ax.set_title("Snap", fontsize=17)
    ax.set_xlabel("distance from home, mm (goes in left to right)", fontsize=12)
    ax.set_ylabel("overlap, both sides together, mm", fontsize=12)

    for ax in (*grid[0], *grid[1, :2]):
        ax.set_aspect("equal")
    for ax in grid[1, 2:]:
        ax.grid(alpha=0.3)
    fig.suptitle(f"Hinge {h.diameter:g} mm, rim {h.rim:g} mm. Sizes in mm. Grey: bottom, orange: lid.", fontsize=18)
    fig.tight_layout(rect=(0, 0, 1, 0.97))
    OUT.mkdir(parents=True, exist_ok=True)
    fig.savefig(OUT / name, dpi=62)


def main() -> None:
    h = one_hinge(sys.argv[1:])
    picture(h, "hinge.png" if h == Hinge() else "custom.png")


if __name__ == "__main__":
    main()
