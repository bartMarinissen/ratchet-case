"""Pictures of the versions in hinge_one_flat.py: cutaways.png, whole_3d.png, cone_side_*.png and cone_pull_*.png.

  uv run hinge_one_flat_draw.py
"""
from collections.abc import Callable, Sequence
from concurrent.futures import ProcessPoolExecutor
from dataclasses import replace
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
from hinge_one_flat import OUT, VERSIONS
from hinge_study import inside
from hinge_shapes import mesh, rod, turn

ONE_FLAT: list[tuple[str, Hinge]] = [(
    f"slot {h.slot_lean:g}° forward, " + (f"barrel cut {h.barrel_cut:.1f} mm" if h.barrel_cut else "barrel whole")
    + f"\nopens {h.open_angle:g}°", h) for h in VERSIONS.values()]
MAIN = Hinge()          # what the cases have
WITH_MAIN = [(f"current hinge (L), opens {MAIN.open_angle:g}°\nslot {MAIN.slot_lean:g}°, lid in at {MAIN.insertion_angle:g}°, overhang {MAIN.flat_lean:.0f}°", MAIN), *ONE_FLAT]
# The two flats of the current hinge at other angles. The lid stays as it is; the flats of most overhang more than 45 degrees.
TWO_FLATS = [WITH_MAIN[0], *((
    f"two flats, opens {h.open_angle:g}°\nslot {h.slot_lean:g}°, lid in at {h.insertion_angle:g}°, overhang {h.flat_lean:.0f}°", h) for h in (
        replace(MAIN, slot_lean=s, insertion_angle=i, open_angle=o)
        for s, i, o in ((0, 52, 105), (15, 37, 105), (30, 22, 105), (15, 42, 115), (30, 27, 115))))]
LID_HEIGHT = 12
COVERED = "#3cffb4"


def whole_lid(h: Hinge) -> Manifold:
    """All with a lid of the same height."""
    return h.cut_lid(h.test_block(LID_HEIGHT))


def cutaways() -> None:
    fig, axes = plt.subplots(3, 3, figsize=(17, 17.5))
    for row, (name, h) in zip(axes, ONE_FLAT):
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


def whole(opened: bool, h: Hinge) -> tuple[np.ndarray, str]:
    """Closed the hinge shows only from behind; open most of it shows from the front."""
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


def side_on(opened: bool, h: Hinge) -> tuple[np.ndarray, str]:
    """The barrel and a cone, seen along the axis with the rear to the right, and how much of the cone the ear covers."""
    barrel, cone = barrel_and_cone(h, opened)
    t = mesh(cone)
    image = picture([(barrel, LID), (cone, by_cover(h))], 90, 0, 8.6, (h.x_knuckle, 0, 0))
    return image, f"ear covers {t.area_faces[covered(h, t)].sum():.0f} mm²"


def against_pull(opened: bool, h: Hinge) -> tuple[np.ndarray, str]:
    """One cone from where it is pulled to, its point to the left, so all green in sight is in the way; and its size as seen from there.

    Closed that is straight up. Forced past fully open the lid turns on the bevels, which pushes the cones square away
    from the bottom's bevel: half the opening angle back from straight up."""
    up = 90 - (h.open_angle - h.lid_bevel) if opened else 90.0
    _, cone = barrel_and_cone(h, opened)
    t = mesh(cone)
    way = np.array([0, np.cos(np.radians(up)), np.sin(np.radians(up))])
    facing = np.clip(t.face_normals @ way, 0, None) * t.area_faces
    middle = h.x_knuckle + h.depth / 2
    image = picture([(cone, by_cover(h))], 0, up, 6.6, (middle, 0, 0))[:, 200:700]
    return image, f"{facing[covered(h, t)].sum():.1f} mm² in the way"


def barrel_and_cone(h: Hinge, opened: bool) -> tuple[Manifold, Manifold]:
    at = lid_at(h, opened)
    cone = h.cones.trim_by_plane((1, 0, 0), h.x_knuckle)       # any cut undoes refining, so that comes last
    return turn(h.lid ^ rod(h.knuckle_r, -h.x_knuckle, h.x_knuckle), at), turn(cone, at).refine_to_length(0.08)


def sheet(shown: list[tuple[str, Hinge]], rows: Sequence[tuple[str, Callable[[Hinge], tuple[np.ndarray, str]]]], path: str) -> None:
    fig, axes = plt.subplots(len(rows), len(shown), figsize=(6 * len(shown), 6.35 * len(rows) + 1))
    with ProcessPoolExecutor(3) as pool:
        for i, (row, (title, make)) in enumerate(zip(axes, rows)):
            for ax, (name, _), (image, note) in zip(row, shown, pool.map(make, [replace(h) for _, h in shown])):
                ax.imshow(image)
                ax.axis("off")
                ax.set_title((f"{name}\n" if i == 0 else "") + title + (f"\n{note}" if note else ""), fontsize=17)
    fig.tight_layout()
    fig.savefig(OUT / path, dpi=75)
    plt.close(fig)


def main() -> None:
    OUT.mkdir(parents=True, exist_ok=True)
    cutaways()
    sheet(ONE_FLAT, [("closed, from behind", partial(whole, False)), ("fully open, from the front", partial(whole, True))], "whole_3d.png")
    along = [("closed", partial(side_on, False)), ("fully open", partial(side_on, True))]
    pulled = [("closed, from above", partial(against_pull, False)), ("fully open, from where it is forced to", partial(against_pull, True))]
    for shown, name in ((WITH_MAIN, "one_flat"), (TWO_FLATS, "two_flats")):
        sheet(shown, along, f"cone_side_{name}.png")
        sheet(shown, pulled, f"cone_pull_{name}.png")


if __name__ == "__main__":
    main()
