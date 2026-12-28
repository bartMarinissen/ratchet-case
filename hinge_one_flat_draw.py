"""Pictures of the versions in hinge_one_flat.py: cutaways.png, whole_3d.png and cone_covered.png.

  uv run hinge_one_flat_draw.py
"""
from collections.abc import Callable, Sequence
from concurrent.futures import ProcessPoolExecutor
from functools import partial
from typing import Any

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from manifold3d import Manifold

from hinge_behind_draw import render
from hinge_draw import BOTTOM, INK, LID, pair, side
from hinge_flats import Hinge
from hinge_one_flat import OUT, VERSIONS, OneFlat
from hinge_study import inside
from hinge_shapes import mesh, rod, turn

SHOWN: list[tuple[str, OneFlat]] = [(
    f"slot {h.slot_lean:g}° forward, " + (f"barrel cut {h.barrel_cut:.1f} mm" if h.barrel_cut else "barrel whole")
    + f"\nopens {h.open_angle:g}°", h) for h in VERSIONS.values()]
LID_HEIGHT = 12
COVERED = "#3cffb4"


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


def lid_at(h: Hinge, opened: bool) -> float:
    return h.open_angle - 0.5 if opened else 0.0


def whole(opened: bool, k: int) -> tuple[np.ndarray, str]:
    """Closed the hinge shows only from behind; open most of it shows from the front."""
    h = SHOWN[k][1]
    parts = [(h.bottom, BOTTOM), (turn(whole_lid(h), lid_at(h, opened)), LID)]
    if opened:
        return picture(parts, 152, 48, 21, (0, 1, 0.5)), ""
    return picture(parts, 28, 12, 27, (0, 0, 1.5)), ""


def by_cover(h: Hinge) -> Callable[[Any], Any]:
    """Colours the faces of a cone that have ear right outside them, across the small gap."""
    def colours(t: Any) -> Any:
        out = np.tile(matplotlib.colors.to_rgb(LID), (len(t.faces), 1))
        out[covered(h, t)] = matplotlib.colors.to_rgb(COVERED)
        return out
    return colours


def covered(h: Hinge, t: Any) -> np.ndarray:
    beyond = t.triangles_center + 0.15 * t.face_normals
    round_side = np.abs(np.abs(t.face_normals[:, 0]) - h.cone_r / np.hypot(h.cone_r, h.depth)) < 0.02
    out = np.zeros(len(beyond), bool)
    step = np.round(beyond[:, 0] / 0.05).astype(int)
    for s in np.unique(step[round_side]):
        here = round_side & (step == s)
        out[here] = inside(side(h.ears, s * 0.05), beyond[here][:, 1:])
    return out


def cone(opened: bool, around: float, above: float, k: int) -> tuple[np.ndarray, str]:
    """The barrel with its cones, and how much of one cone the ear covers."""
    h = SHOWN[k][1]
    at = lid_at(h, opened)
    barrel = turn(h.lid ^ rod(h.knuckle_r, -h.x_knuckle, h.x_knuckle), at)
    cones = turn(h.cones.trim_by_plane((1, 0, 0), h.x_knuckle), at).refine_to_length(0.12)
    t = mesh(cones)
    image = picture([(barrel, LID), (cones, by_cover(h))], around, above, 8.6, (h.x_knuckle, 0, 0))
    return image, f"ear covers {t.area_faces[covered(h, t)].sum():.0f} mm²" if above == 0 else ""


def sheet(rows: Sequence[tuple[str, Callable[[int], tuple[np.ndarray, str]]]], path: str) -> None:
    fig, axes = plt.subplots(len(rows), 3, figsize=(18, 6.35 * len(rows) + 1))
    with ProcessPoolExecutor(3) as pool:
        for i, (row, (title, make)) in enumerate(zip(axes, rows)):
            for ax, (name, _), (image, note) in zip(row, SHOWN, pool.map(make, range(3))):
                ax.imshow(image)
                ax.axis("off")
                ax.set_title((f"{name}\n" if i == 0 else "") + title + (f": {note}" if note else ""), fontsize=17)
    fig.tight_layout()
    fig.savefig(OUT / path, dpi=75)
    plt.close(fig)


def main() -> None:
    OUT.mkdir(parents=True, exist_ok=True)
    cutaways()
    sheet([("closed, from behind", partial(whole, False)), ("fully open, from the front", partial(whole, True))], "whole_3d.png")
    rows = [(f"{state}{seen}", partial(cone, opened, around, above)) for state, opened in (("closed", False), ("fully open", True))
            for seen, around, above in (("", 90, 0), (", from the front", 128, 25), (", from behind", 52, 25))]
    sheet(rows, "cone_covered.png")


if __name__ == "__main__":
    main()
