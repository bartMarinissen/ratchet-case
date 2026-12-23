"""Study of slot_lean against insertion_angle: study.csv, study.png and study_cuts.png.

  uv run hinge_study.py                 the whole map, under a minute
  uv run hinge_study.py rim=1.0         the same for another version

For every pair of angles, with the lid closed at its real height:
  seen     mm of the slot's opening that show from behind, from the worst height of the
           eye (30 degrees below to 80 above level); up to radial_gap is only a glimpse
           through the gap between lid and ear
  window   height of the opening in the rear of the lid above the parting plane; the
           lid's rear wall is cut away as far as the ears need to get out
  lean     how far the flats lean from vertical when the lid is printed upside down
  blocked  how far the slots are too narrow for the cones when closed, mm: the hold
           against a pull along the slot, the worst direction
  hold_up  the same against a pull straight up. The pull is then slot_lean away from
           the slot, so only part of it works along the slot and the rest adds friction.
           A measure to compare angles with, not a force
"""
import csv
import math
import sys
from concurrent.futures import ProcessPoolExecutor
from dataclasses import replace
from typing import Any, NamedTuple

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from manifold3d import CrossSection
from matplotlib.colors import LinearSegmentedColormap, ListedColormap

from hinge_draw import pair, side
from hinge_flats import OUT, Hinge, blocked_at, one_hinge
from hinge_shapes import turn

LEANS = [float(v) for v in range(-20, 66, 5)]
ANGLES = [float(v) for v in range(15, 111, 5)]
LID_HEIGHT = 13.6
FRICTION = 0.3
CASES = [(30.0, 15.0), (15.0, 30.0), (0.0, 45.0), (55.0, 80.0)]     # drawn in study_cuts.png


class Row(NamedTuple):
    slot_lean: float
    insertion_angle: float
    seen: float
    window: float
    lean: float
    blocked: float
    hold_up: float


def inside(section: CrossSection, points: np.ndarray) -> np.ndarray:
    """Which points lie in the section (even-odd rule)."""
    odd = np.zeros(len(points), bool)
    x, y = points.T
    for p in section.to_polygons():
        a, b = np.asarray(p, float), np.roll(np.asarray(p, float), -1, 0)
        for (x0, y0), (x1, y1) in zip(a, b):
            if y0 != y1:
                odd ^= ((y0 > y) != (y1 > y)) & (x < (x1 - x0) * (y - y0) / (y1 - y0) + x0)
    return odd


def seen_from_behind(h: Hinge, section: CrossSection) -> float:
    half = float(np.arcsin(h.half_slot(h.radius) / h.radius))
    edges = np.radians(h.way_out) + np.linspace(-half, half, 41)
    at = (edges[1:] + edges[:-1]) / 2
    out = np.c_[np.cos(at), np.sin(at)]
    views = np.radians(np.arange(-30, 81, 5))
    ways = np.c_[np.cos(views), np.sin(views)]
    steps = np.r_[np.arange(0.1, 3, 0.1), np.arange(3, 16, 0.25)]
    points = 0.99 * h.radius * out[:, None, None] + ways[None, :, None] * steps[None, None, :, None]
    clear = ~inside(section, points.reshape(-1, 2)).reshape(points.shape[:3]).any(2)
    shows = np.abs(out @ ways.T) * h.radius * 2 * half / len(at)      # as wide as it looks from there
    return float((clear * shows).sum(0).max())


def study(h: Hinge) -> Row:
    lid = h.cut_lid(h.test_block(LID_HEIGHT))
    x = h.x_ear + 0.3
    section = side(lid, x) + side(h.bottom, x)
    heights = np.arange(0.05, LID_HEIGHT, 0.05)
    solid = inside(side(lid, x), np.c_[np.full(len(heights), h.radius - 0.02), heights])
    window = float(heights[solid].min()) if solid.any() else LID_HEIGHT
    blocked, a = blocked_at(h, 0), math.radians(abs(h.slot_lean))
    along = math.cos(a) - FRICTION * math.sin(a)
    return Row(h.slot_lean, h.insertion_angle, seen_from_behind(h, section), window, h.flat_lean,
               blocked, blocked / along if along > 0.05 else math.inf)


BLUES = LinearSegmentedColormap.from_list("blues", ["#cce3fd", "#84b9f3", "#338ced", "#1b64be", "#0e3d7e"])
INK, SOFT = "#191919", "#666666"


def maps(h: Hinge, rows: list[Row]) -> None:
    def grid(name: str) -> np.ndarray:
        return np.array([getattr(r, name) for r in rows]).reshape(len(LEANS), len(ANGLES)).T
    edge = (LEANS[0] - 2.5, LEANS[-1] + 2.5, ANGLES[0] - 2.5, ANGLES[-1] + 2.5)
    designed = h.radius * math.tan(math.radians(h.lid_bevel))
    shows, cut_away, steep = grid("seen") > h.radial_gap, grid("window") > designed + 0.4, grid("lean") > 45.1
    fine = ~(shows | cut_away | steep)

    fig = plt.figure(figsize=(25, 13))
    spec = fig.add_gridspec(2, 4)
    ax = fig.add_subplot(spec[:, :2])
    ax.imshow(np.zeros_like(fine, float), extent=edge, origin="lower", cmap=ListedColormap(["#ececec"]), aspect="auto")
    hold = np.where(fine, grid("hold_up"), np.nan)
    shown = ax.imshow(hold, extent=edge, origin="lower", cmap=BLUES, aspect="auto", vmin=1.2, vmax=3)
    for (i, j), v in np.ndenumerate(hold):
        if fine[i, j]:
            ax.text(LEANS[j], ANGLES[i], f"{v:.1f}", ha="center", va="center", fontsize=12,
                    color="white" if v > 2.1 else INK)
    for mask, style in ((shows, "-"), (steep, "--"), (cut_away, ":")):
        ax.contour(LEANS, ANGLES, mask.astype(float), [0.5], colors=[INK], linewidths=2, linestyles=[style])
    for x, y, text in ((-15.5, 63, "slot shows\nfrom behind\n(solid line)"), (24, 62, "flats overhang more than 45°\n(dashed line)"),
                       (47, 102, "lid's rear wall cut away\n(dotted line)")):
        ax.text(x, y, text, ha="center", va="center", fontsize=15, color=INK,
                bbox=dict(fc="#ececec", ec="none", pad=2))
    for name, (s, a) in zip("ABC", CASES):
        ax.plot(s, a, "s", ms=34, mfc="none", mec="#f47230", mew=3.5)
        ax.annotate(f"{name}: {s:g}° / {a:g}°", (s + 2.3, a + 1.8), (s + 7, a + 6), fontsize=17, color=INK, weight="bold",
                    arrowprops=dict(arrowstyle="-", color="#f47230", lw=2))
    ax.set_title("Hold when closed, pulled straight up, where all three conditions are met", fontsize=18, loc="left")
    ax.set_xlabel("slot lean, degrees   (← back      0 = straight up      forward →)", fontsize=15)
    ax.set_ylabel("insertion angle, degrees", fontsize=15)
    ax.tick_params(labelsize=13)
    fig.colorbar(shown, ax=ax, shrink=0.5, pad=0.01).set_label("mm blocked, allowing for the direction of the pull", fontsize=13)
    small: list[tuple[str, str, float, float]] = [
        ("seen", "Slot showing from behind, mm", 0, 1.2), ("lean", "Overhang of the flats on the lid, degrees", 0, 90),
        ("window", f"Opening in the lid's rear wall, mm (lid {LID_HEIGHT:g})", designed, LID_HEIGHT),
        ("blocked", "Blocked along the slot when closed, mm", 1.2, 3)]
    for k, (name, title, low, high) in enumerate(small):
        ax = fig.add_subplot(spec[k // 2, 2 + k % 2])
        shown = ax.imshow(grid(name), extent=edge, origin="lower", cmap=BLUES, aspect="auto", vmin=low, vmax=high)
        for s, a in CASES[:3]:
            ax.plot(s, a, "s", ms=11, mfc="none", mec="#f47230", mew=2.5)
        ax.set_title(title, fontsize=15, loc="left")
        ax.set_xlabel("slot lean", fontsize=12)
        ax.set_ylabel("insertion angle", fontsize=12)
        fig.colorbar(shown, ax=ax, pad=0.02)
    fig.tight_layout()
    fig.savefig(OUT / "study.png", dpi=62)
    plt.close(fig)


def cuts(base: Hinge, rows: list[Row]) -> None:
    found = {(r.slot_lean, r.insertion_angle): r for r in rows}
    fig, axes = plt.subplots(2, len(CASES), figsize=(6 * len(CASES), 13))
    for i, (s, a) in enumerate(CASES):
        h, r = replace(base, slot_lean=s, insertion_angle=a), found[s, a]
        lid, x = h.cut_lid(h.test_block(LID_HEIGHT)), h.x_ear + 0.3
        for ax, angle, out in ((axes[0, i], a, 1.1 * h.radius), (axes[1, i], 0.0, 0.0)):
            draw_on: Any = ax
            pair(draw_on, side(h.bottom, x), side(h.along_slot(turn(lid, angle), out), x))
            ax.set_xlim(-12, 18)
            ax.set_ylim(-8.5, 20)
            ax.set_aspect("equal")
            ax.axis("off")
        axes[0, i].set_title(f"{'ABCD'[i]}: slot {s:g}° forward, lid in at {a:g}°", fontsize=18)
        axes[1, i].set_title(f"closed: blocked {r.blocked:.1f} mm, overhang {r.lean:.0f}°\nopening in rear wall {r.window:.1f} mm",
                             fontsize=15)
    fig.tight_layout()
    fig.savefig(OUT / "study_cuts.png", dpi=62)
    plt.close(fig)


def main() -> None:
    base = one_hinge(["open_angle=110", "bevel_shift=0", *sys.argv[1:]])
    pairs = [replace(base, slot_lean=s, insertion_angle=a) for s in LEANS for a in ANGLES]
    with ProcessPoolExecutor(5) as pool:
        rows = list(pool.map(study, pairs, chunksize=6))
    OUT.mkdir(parents=True, exist_ok=True)
    with open(OUT / "study.csv", "w", newline="", encoding="utf8") as f:
        out = csv.writer(f)
        out.writerow(Row._fields)
        out.writerows([[round(v, 3) for v in row] for row in rows])
    maps(base, rows)
    cuts(base, rows)


if __name__ == "__main__":
    main()
