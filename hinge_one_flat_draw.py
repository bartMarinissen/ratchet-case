"""Pictures of the versions in hinge_one_flat.py: cutaways.png, whole_3d.png and ears_and_barrel.png.

  uv run hinge_one_flat_draw.py
"""
from collections.abc import Callable
from concurrent.futures import ProcessPoolExecutor
from functools import partial
from typing import Any

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from manifold3d import Manifold
from matplotlib.collections import LineCollection

from hinge_behind_draw import render
from hinge_draw import BOTTOM, INK, LID, pair, side
from hinge_flats import Hinge
from hinge_one_flat import OUT, VERSIONS, OneFlat
from hinge_shapes import mesh, rod, turn

SHOWN: list[tuple[str, OneFlat]] = [(
    f"slot {h.slot_lean:g}° forward, " + (f"barrel cut {h.barrel_cut:.1f} mm" if h.barrel_cut else "barrel whole")
    + f"\nopens {h.open_angle:g}°", h) for h in VERSIONS.values()]
LID_HEIGHT = 12


def whole_lid(h: Hinge) -> Manifold:
    """All with a lid of the same height."""
    return h.cut_lid(h.test_block(LID_HEIGHT))


def cutaways() -> None:
    fig, axes = plt.subplots(3, 3, figsize=(17, 17.5))
    for row, (name, h) in zip(axes, SHOWN):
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
    fig.savefig(OUT / "cutaways.png", dpi=75)
    plt.close(fig)


def picture(items: list[tuple[Manifold, Any]], around: float, above: float, span: float, centre: tuple[float, float, float]) -> np.ndarray:
    fig, ax = plt.subplots()
    render(ax, items, around, above, span, centre, "", 900)
    image = np.asarray(ax.images[0].get_array())
    plt.close(fig)
    return image


def edges(m: Manifold, around: float, above: float, span: float, centre: tuple[float, float, float], size: int = 900) -> np.ndarray:
    """The sharp edges of m, hidden ones too, where picture() puts them: from and to, in pixels."""
    a, e = np.radians(around), np.radians(above)
    right = np.array([-np.cos(a), np.sin(a), 0])
    up = np.cross([np.sin(a) * np.cos(e), np.cos(a) * np.cos(e), np.sin(e)], right)
    t = mesh(m)
    ends = t.vertices[t.face_adjacency_edges[t.face_adjacency_angles > 0.3]] - np.array(centre)
    out: np.ndarray = np.stack([ends @ right, -(ends @ up)], axis=-1) * size / span + size / 2
    return out


def lid_at(h: Hinge, opened: bool) -> float:
    return h.open_angle - 0.5 if opened else 0.0


def whole(opened: bool, k: int) -> tuple[np.ndarray, np.ndarray | None]:
    """Closed the hinge shows only from behind; open most of it shows from the front."""
    h = SHOWN[k][1]
    parts = [(h.bottom, BOTTOM), (turn(whole_lid(h), lid_at(h, opened)), LID)]
    if opened:
        return picture(parts, 152, 48, 21, (0, 1, 0.5)), None
    return picture(parts, 28, 12, 27, (0, 0, 1.5)), None


def ears_and_barrel(opened: bool, around: float, k: int) -> tuple[np.ndarray, np.ndarray | None]:
    """Nothing else of the two parts; the ears translucent, with all their edges."""
    h = SHOWN[k][1]
    barrel = turn(h.lid ^ rod(h.knuckle_r, -h.x_end, h.x_end), lid_at(h, opened))
    ears = h.ears ^ rod(h.radius, -h.x_end, h.x_end)       # without their feet
    middle = (0.0, 0.0, 0.0)
    alone = picture([(barrel, LID)], around, 25, 17.5, middle)
    both_parts = picture([(barrel, LID), (ears, BOTTOM)], around, 25, 17.5, middle)
    return 0.72 * alone + 0.28 * both_parts, edges(ears, around, 25, 17.5, middle)


def sheet(rows: list[tuple[str, Callable[[int], tuple[np.ndarray, np.ndarray | None]]]], path: str) -> None:
    fig, axes = plt.subplots(len(rows), 3, figsize=(18, 6.35 * len(rows) + 1))
    with ProcessPoolExecutor(3) as pool:
        for i, (row, (title, make)) in enumerate(zip(axes, rows)):
            for ax, (name, _), (image, lines) in zip(row, SHOWN, pool.map(make, range(3))):
                ax.imshow(image)
                if lines is not None:
                    ax.add_collection(LineCollection(list(lines), colors=INK, lw=1.3))
                ax.axis("off")
                ax.set_title((f"{name}\n" if i == 0 else "") + title, fontsize=17)
    fig.tight_layout()
    fig.savefig(OUT / path, dpi=75)
    plt.close(fig)


def main() -> None:
    OUT.mkdir(parents=True, exist_ok=True)
    cutaways()
    sheet([("closed, from behind", partial(whole, False)), ("fully open, from the front", partial(whole, True))], "whole_3d.png")
    sheet([("closed, from the front", partial(ears_and_barrel, False, 150)), ("closed, from behind", partial(ears_and_barrel, False, 30)),
           ("fully open, from the front", partial(ears_and_barrel, True, 150)),
           ("fully open, from behind", partial(ears_and_barrel, True, 30))], "ears_and_barrel.png")


if __name__ == "__main__":
    main()
