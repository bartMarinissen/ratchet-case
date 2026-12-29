"""Pictures of the versions in hinge_one_flat.py: cutaways.png, and contact_*.png.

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
COVERED, FREE = "#ff9020", "#c4c8cc"       # the cone where it lies against an ear, and the rest
PULL = "#7a2fb5"
LID_BLUE = "#8db4dc"       # orange is for contact here
Seen = tuple[np.ndarray, str, float | None]       # picture, note, and which way to draw the pull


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


def whole(opened: bool, h: Hinge) -> Seen:
    """The hinge in this position, rear to the right: closed from behind and open from the front, where most of it shows."""
    parts = [(h.bottom, BOTTOM), (turn(whole_lid(h), lid_at(h, opened)), LID_BLUE)]
    if opened:
        return picture(parts, 126, 30, 27, (0, 3, 0)), "", None
    return picture(parts, 54, 16, 27, (0, 0, 2)), "", None


def pull(opened: bool, h: Hinge) -> float:
    """Which way the cones are pulled, in degrees, 0 to the rear and 90 up.

    Closed that is straight up. Forced past fully open the lid levers on the bevels, which pushes the cones square away
    from the bottom's bevel: half the opening angle back from straight up."""
    return 90 - (h.open_angle - h.lid_bevel) if opened else 90.0


def by_cover(h: Hinge, from_below: bool = False) -> Callable[[Any], Any]:
    """Colours the faces of a cone that have ear right outside them, across the small gap."""
    def colours(t: Any) -> Any:
        out = np.tile(matplotlib.colors.to_rgb(FREE), (len(t.faces), 1))
        out[covered(h, t)] = matplotlib.colors.to_rgb(COVERED)
        if from_below:
            return out
        lit = np.clip(t.face_normals @ np.array([0.1, 0.6, 0.79]), 0, 1)       # the light of render(), with weaker shadows
        return out * ((0.78 + 0.25 * lit) / (0.4 + 0.7 * lit))[:, None]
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


def side_on(opened: bool, h: Hinge) -> Seen:
    """The barrel and a cone, seen along the axis with the rear to the right."""
    barrel, cone = barrel_and_cone(h, opened)
    return picture([(barrel, FREE), (cone, by_cover(h))], 90, 0, 11, (h.x_knuckle, 0, 0)), "", pull(opened, h)


def one_cone(opened: bool, front: bool, h: Hinge) -> Seen:
    """The side of a cone that the pull presses against the ear, or the other side, and the contact in sight there."""
    up = pull(opened, h)
    _, cone = barrel_and_cone(h, opened)
    t = mesh(cone)
    way = np.array([0, np.cos(np.radians(up)), np.sin(np.radians(up))]) * (1 if front else -1)
    facing = np.clip(t.face_normals @ way, 0, None) * t.area_faces
    around, above = (0, up) if front else (180, -up)
    image = picture([(cone, by_cover(h, above < 0))], around, above, 6.6, (h.x_knuckle + h.depth / 2, 0, 0))
    return image, f"{facing[covered(h, t)].sum():.1f} mm² of contact", None


def barrel_and_cone(h: Hinge, opened: bool) -> tuple[Manifold, Manifold]:
    at = lid_at(h, opened)
    cone = h.cones.trim_by_plane((1, 0, 0), h.x_knuckle)       # any cut undoes refining, so that comes last
    return turn(h.lid ^ rod(h.knuckle_r, -h.x_knuckle, h.x_knuckle), at), turn(cone, at).refine_to_length(0.08)


def sheet(shown: list[tuple[str, Hinge]], rows: Sequence[tuple[str, Callable[[Hinge], Seen]]], title: str, path: str) -> None:
    fig, axes = plt.subplots(len(rows), len(shown), figsize=(5.4 * len(shown), 5.6 * len(rows) + 2))
    with ProcessPoolExecutor(3) as pool:
        for i, (row, (what, make)) in enumerate(zip(axes, rows)):
            for ax, (name, _), (image, note, way) in zip(row, shown, pool.map(make, [replace(h) for _, h in shown])):
                ax.imshow(image)
                ax.axis("off")
                if way is not None:
                    a, mm = np.radians(way), len(image) / 11
                    tail, tip = ([len(image) / 2 + r * mm * np.cos(a), len(image) / 2 - r * mm * np.sin(a)] for r in (4.0, 5.4))
                    ax.annotate("", tip, tail, arrowprops=dict(arrowstyle="-|>", color=PULL, lw=5, mutation_scale=32, shrinkA=0, shrinkB=0))
                ax.set_title((f"{name}\n\n" if i == 0 else "") + what + (f"\n{note}" if note else ""), fontsize=16)
    fig.suptitle(title, fontsize=28, weight="bold")
    fig.tight_layout(rect=(0, 0, 1, 0.985))
    fig.savefig(OUT / path, dpi=75)
    plt.close(fig)


def main() -> None:
    OUT.mkdir(parents=True, exist_ok=True)
    cutaways()
    for shown, name in ((WITH_MAIN, "one_flat"), (TWO_FLATS, "two_flats")):
        for opened, position in ((False, "closed"), (True, "open")):
            sheet(shown, [("the hinge", partial(whole, opened)), ("cone side on, rear to the right", partial(side_on, opened)),
                          ("seen from the arrow's point", partial(one_cone, opened, True)),
                          ("the opposite side", partial(one_cone, opened, False))],
                  "CLOSED, lid pulled straight up" if not opened else "FULLY OPEN, lid forced further", f"contact_{name}_{position}.png")


if __name__ == "__main__":
    main()
