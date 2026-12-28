"""Pictures of the versions in hinge_one_flat.py: cutaways.png, sections_3d.png and ears_and_barrel.png.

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

from hinge_behind_draw import render
from hinge_draw import BOTTOM, INK, LID, pair, side
from hinge_flats import Hinge
from hinge_one_flat import OUT, VERSIONS, OneFlat
from hinge_shapes import rod, turn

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


def cut_open(h: Hinge, angle: float, out: float = 0) -> np.ndarray:
    """Without the half that is nearer than the base of the cone."""
    x = h.x_ear + 0.25
    parts = [(h.bottom, BOTTOM), (h.along_slot(turn(whole_lid(h), angle), out), LID)]
    if out:
        return picture([(m.trim_by_plane((-1, 0, 0), -x), at_cut(x, c)) for m, c in parts], 62, 18, 28, (x, -1, 3.5))
    return picture([(m.trim_by_plane((-1, 0, 0), -x), at_cut(x, c)) for m, c in parts], 62, 18, 15, (x, 0, 0.6))


def state(h: Hinge, which: str) -> tuple[float, float]:
    """The angle of the lid, and how far it is out along the slot."""
    return {"in": (h.insertion_angle, 1.15 * h.radius), "closed": (0.0, 0.0), "open": (h.open_angle - 0.5, 0.0)}[which]


def cut_at(which: str, k: int) -> np.ndarray:
    h = SHOWN[k][1]
    return cut_open(h, *state(h, which))


def ears_and_barrel(which: str, k: int) -> np.ndarray:
    """Nothing else of the two parts, and the ears translucent."""
    h = SHOWN[k][1]
    angle, out = state(h, which)
    barrel = h.along_slot(turn(h.lid ^ rod(h.knuckle_r, -h.x_end, h.x_end), angle), out)
    ears = h.ears ^ rod(h.radius, -h.x_end, h.x_end)       # without their feet
    view = (125, 24, 20 if out else 16, (0, -1.5, 2) if out else (0, 0, 0))
    alone, both_parts = (picture(p, *view) for p in ([(barrel, LID)], [(barrel, LID), (ears, BOTTOM)]))
    return 0.6 * alone + 0.4 * both_parts


def sheet(rows: list[tuple[str, Callable[[int], np.ndarray]]], path: str) -> None:
    fig, axes = plt.subplots(len(rows), 3, figsize=(18, 6.35 * len(rows)))
    with ProcessPoolExecutor(3) as pool:
        for i, (row, (title, make)) in enumerate(zip(axes, rows)):
            for ax, (name, _), image in zip(row, SHOWN, pool.map(make, range(3))):
                ax.imshow(image)
                ax.axis("off")
                ax.set_title((f"{name}\n" if i == 0 else "") + title, fontsize=17)
    fig.tight_layout()
    fig.savefig(OUT / path, dpi=75)
    plt.close(fig)


def main() -> None:
    OUT.mkdir(parents=True, exist_ok=True)
    states = {"in": "going in at 15°", "closed": "closed", "open": "fully open"}
    cutaways()
    sheet([(title, partial(cut_at, which)) for which, title in states.items()], "sections_3d.png")
    sheet([(title, partial(ears_and_barrel, which)) for which, title in states.items()], "ears_and_barrel.png")


if __name__ == "__main__":
    main()
