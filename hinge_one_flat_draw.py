"""Pictures of the versions in hinge_one_flat.py: for each of its SETS cutaways, closed_open and 3d.

  uv run hinge_one_flat_draw.py
"""
from collections.abc import Callable
from concurrent.futures import ProcessPoolExecutor
from typing import Any

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from manifold3d import CrossSection, Manifold
from matplotlib.lines import Line2D
from matplotlib.patches import Arc

from hinge_behind_draw import render
from hinge_draw import BOTTOM, INK, LID, pair, side
from hinge_flats import Hinge
from hinge_one_flat import OUT, VERSIONS
from hinge_shapes import turn

HOLDS, PULL = "#12805c", "#7a2fb5"
SHOWN: list[tuple[str, Hinge]] = [(
    f"flat {'at the rear' if h.rear_flat else 'in front'}, opens {h.open_angle:g}°\nslot {h.slot_lean:g}° forward, lid in at {h.insertion_angle:g}°", h) for h in VERSIONS.values()]
LID_HEIGHT = 12
SETS = {"lowest": range(0, 3), "barrel": range(3, 6)}       # which of them go in one picture


def whole_lid(h: Hinge) -> Manifold:
    """All with a lid of the same height."""
    return h.cut_lid(h.test_block(LID_HEIGHT))


def held(h: Hinge, lid_angle: float) -> list[tuple[float, float]]:
    """Where cone and hollow touch, seen along the axis: from and to, in degrees, 0 to the rear and 90 up."""
    x, r = h.x_ear + 0.03, h.hollow_r - h.side_gap
    ear = side(h.bottom, x)
    cone = side(turn(h.lid, lid_angle), x)
    at = np.radians(np.arange(-180, 180, 1.0))
    def solid(section: CrossSection, radius: float) -> np.ndarray:
        dot = CrossSection.circle(0.02, 8)
        return np.array([(section ^ dot.translate((radius * float(np.cos(a)), radius * float(np.sin(a))))).area() > 1e-4 for a in at])
    both_there = solid(ear, r + 0.1) & solid(cone, r - 0.12)
    out: list[tuple[float, float]] = []
    for a, there, before in zip(np.degrees(at), both_there, np.r_[False, both_there[:-1]]):
        if there and before:
            out[-1] = (out[-1][0], float(a))
        elif there:
            out.append((float(a), float(a)))
    return out


def cutaways(ks: range, name_of: str) -> None:
    fig, axes = plt.subplots(3, 3, figsize=(17, 17.5))
    for row, (name, h) in zip(axes, [SHOWN[k] for k in ks]):
        lid, x = whole_lid(h), h.x_ear + 0.03
        for ax, angle, out, title in ((row[0], h.insertion_angle, 1.15 * h.radius, f"going in at {h.insertion_angle:g}°"),
                                      (row[1], 0.0, 0.0, "closed"), (row[2], h.open_angle - 0.5, 0.0, f"fully open, {h.open_angle:g}°")):
            pair(ax, side(h.bottom, x), side(h.along_slot(turn(lid, angle), out), x))
            if out:
                a = np.radians(h.way_out)
                way = np.array([np.cos(a), np.sin(a)])
                tip = np.array([-7.5, 1.6]) if h.slot_lean > 60 else 7.6 * way + (4.6 if h.slot_lean > 30 else 7) * np.array([-np.sin(a), np.cos(a)])
                ax.annotate("", tip, tip + 4.5 * way,
                            arrowprops=dict(arrowstyle="-|>", color=INK, lw=2.5, mutation_scale=22))
            ax.set(xlim=(-16.5, 13.5), ylim=(-9, 19), aspect="equal")
            ax.axis("off")
            ax.set_title(title, fontsize=15)
        row[0].text(-16.3, 18.6, name, fontsize=17, weight="bold", va="top", color=INK)
    fig.tight_layout()
    fig.savefig(OUT / f"{name_of}_cutaways.png", dpi=75)
    plt.close(fig)


def closed_open(ks: range, name_of: str) -> None:
    """Close up, with where the cone is held and which way it is pulled."""
    fig, axes = plt.subplots(2, 3, figsize=(19, 14.8))
    for k, (name, h) in enumerate(SHOWN[k] for k in ks):
        lid, x = whole_lid(h), h.x_ear + 0.03
        under = h.open_angle - h.lid_bevel
        for ax, angle, pull, title in ((axes[0, k], 0.0, 90.0, "closed, lid pulled straight up"),
                                       (axes[1, k], h.open_angle - 0.5, 90 - under, "fully open, lid forced further")):
            pair(ax, side(h.bottom, x), side(turn(lid, angle), x))
            for a, b in held(h, angle):
                ax.add_patch(Arc((0, 0), 2 * h.hollow_r, 2 * h.hollow_r, theta1=a, theta2=b, color=HOLDS, lw=7, zorder=6))
            p = np.radians(pull)
            way = np.array([np.cos(p), np.sin(p)])
            ax.annotate("", way * 2.5, way * -0.3, zorder=8, arrowprops=dict(arrowstyle="-|>", color=PULL, lw=4.5, mutation_scale=30, shrinkA=0, shrinkB=0))
            ax.set(xlim=(-6.2, 6.2), ylim=(-5.6, 6.4), aspect="equal")
            ax.axis("off")
            ax.set_title((f"{name}\n" if angle == 0 else "") + title, fontsize=17)
    fig.legend([Line2D([], [], color=HOLDS, lw=7), Line2D([], [], color=PULL, lw=4.5)],
               ["ear and cone touch here", "pull on the cone"], loc="lower center", ncols=2, fontsize=16, frameon=False)
    fig.tight_layout(rect=(0, 0.04, 1, 0.98), h_pad=3)
    fig.savefig(OUT / f"{name_of}_closed_open.png", dpi=75)
    plt.close(fig)


def at_cut(x: float, colour: str) -> Any:
    """Colours the faces of a cut at this x lighter than the rest, whatever way the light comes."""
    def colours(t: Any) -> Any:
        out = np.tile(matplotlib.colors.to_rgb(colour), (len(t.faces), 1))
        cut = (t.face_normals[:, 0] > 0.999) & (np.abs(t.triangles_center[:, 0] - x) < 1e-3)
        out[cut] = (0.6 * out[cut] + 0.4) / 0.47        # render() darkens faces that look along the axis to 0.47
        return out
    return colours


def picture(items: list[tuple[Manifold, Any]], around: float, above: float, span: float, centre: tuple[float, float, float]) -> np.ndarray:
    fig, ax = plt.subplots()
    render(ax, items, around, above, span, centre, "", 900)
    image = np.asarray(ax.images[0].get_array())
    plt.close(fig)
    return image


def behind(k: int) -> np.ndarray:
    h = SHOWN[k][1]
    return picture([(h.bottom, BOTTOM), (whole_lid(h), LID)], 35, 22, 27, (0, 0, 2.5))


def cut_open(h: Hinge, angle: float) -> np.ndarray:
    """Without the half that is nearer than the base of the cone."""
    x = h.x_ear + 0.25
    parts = [(h.bottom, BOTTOM), (turn(whole_lid(h), angle), LID)]
    return picture([(m.trim_by_plane((-1, 0, 0), -x), at_cut(x, c)) for m, c in parts], 62, 18, 15, (x, 0, 0.6))


def cut_closed(k: int) -> np.ndarray:
    h = SHOWN[k][1]
    return cut_open(h, 0)


def cut_wide(k: int) -> np.ndarray:
    h = SHOWN[k][1]
    return cut_open(h, h.open_angle - 0.5)


def wide_open(k: int) -> np.ndarray:
    h = SHOWN[k][1]
    return picture([(h.bottom, BOTTOM), (turn(whole_lid(h), h.open_angle - 0.5), LID)], 145, 38, 28, (0, 2, 1))


def lid_printed(k: int) -> np.ndarray:
    """Upside down."""
    h = SHOWN[k][1]
    return picture([(whole_lid(h).rotate((180, 0, 0)).rotate((0, 0, 180)), LID)], 40, 28, 25, (0, 0, -3))


def slots(k: int) -> np.ndarray:
    h = SHOWN[k][1]
    return picture([(h.bottom, BOTTOM)], 145, 38, 25, (0, 0, -2))


def sheet(ks: range, rows: list[tuple[str, Callable[[int], np.ndarray]]], path: str) -> None:
    fig, axes = plt.subplots(len(rows), 3, figsize=(18, 6.35 * len(rows)))
    with ProcessPoolExecutor(3) as pool:
        for i, (row, (title, make)) in enumerate(zip(axes, rows)):
            for ax, (name, _), image in zip(row, [SHOWN[k] for k in ks], pool.map(make, ks)):
                ax.imshow(image)
                ax.axis("off")
                ax.set_title((f"{name}\n" if i == 0 else "") + title, fontsize=17)
    fig.tight_layout()
    fig.savefig(OUT / path, dpi=75)
    plt.close(fig)


def main() -> None:
    OUT.mkdir(parents=True, exist_ok=True)
    for name, ks in SETS.items():
        cutaways(ks, name)
        closed_open(ks, name)
        sheet(ks, [("closed, cut open through an ear", cut_closed), ("fully open, cut open through an ear", cut_wide),
                   ("closed, from behind", behind), ("fully open, from the front", wide_open),
                   ("lid, upside down as printed", lid_printed), ("bottom, from the front", slots)], f"{name}_3d.png")


if __name__ == "__main__":
    main()
