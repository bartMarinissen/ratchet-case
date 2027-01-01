"""Pairs of hinges on one small case: A as usual, B mirrored top to bottom, with its ears on the lid.

  uv run --all-groups hinge_mirrored.py       build and draw all pairs, in case/hinge_test_mirrored/

Both go on in one movement if they share the insertion angle, and the leans of their slots, both as designed before
mirroring, add up to minus that angle. HINGE.md has the study.
"""
import math
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
from manifold3d import Manifold

from full_case_draw import BOX, render
from hinge_draw import LID, pair, side
from hinge_flats import Hinge
from hinge_ideas import Idea
from hinge_one_flat import OneFlat
from hinge_shapes import box, export, go, turn

OUT = Path(__file__).parent / "case" / "hinge_test_mirrored"
APART, HALF, HIGH = 11.0, 23.0, 13.0        # each hinge from the middle, half the width, height of each part
Pair = tuple[Hinge, Hinge]


def furthest_back(rear: float) -> float:
    """The most backward slot that stays hidden; rear is from the slot's middle to its rear edge, in mm, at the hollow."""
    h = Hinge()
    return math.degrees(math.asin(rear / h.hollow_r)) - (90 - h.open_angle / 2)


HALF_SLOT = Hinge().half_slot(Hinge().hollow_r)
NORMAL, CONE = furthest_back(HALF_SLOT), furthest_back(OneFlat().flat_offset)
PAIRS: dict[str, Pair] = {
    "normal": (Hinge(slot_lean=NORMAL, insertion_angle=-2 * NORMAL),) * 2,
    "off_centre": (Idea(slot_lean=-15, insertion_angle=30, offset=-0.4),) * 2,
    "normal_and_half_cone": (Hinge(slot_lean=NORMAL, insertion_angle=-NORMAL - CONE),
                             OneFlat(slot_lean=CONE, insertion_angle=-NORMAL - CONE, rear_flat=True)),
}


def up(m: Manifold) -> Manifold:
    return m.mirror((0, 0, 1))


def build(p: Pair) -> tuple[Manifold, Manifold]:
    """Bottom and closed lid. A is at the left, seen from the front."""
    a, b = p
    bottom, lid = (box(-HALF, HALF, a.front, a.radius, min(z, 0), max(z, 0)).translate((APART, 0, 0)) for z in (-HIGH, HIGH))
    bottom, lid = (m.translate((-2 * APART, 0, 0)) for m in (a.cut_bottom(bottom), a.cut_lid(lid)))
    bottom, lid = up(b.cut_lid(up(bottom), False)), up(b.cut_bottom(up(lid), False))
    return bottom.translate((APART, 0, 0)), lid.translate((APART, 0, 0))


def picture_3d() -> None:
    fig, axes = plt.subplots(len(PAIRS), 4, figsize=(24, 5.6 * len(PAIRS)))
    for row, (name, p) in zip(axes, PAIRS.items()):
        (bottom, lid), i = build(p), p[0].insertion_angle
        title = name.replace("_", " ")
        off = go(turn(lid, i), 9, p[0].way_out)
        for ax, what, m, elev, azim in ((row[0], f"{title}, {i:.1f}°\ngoing on, from the front", off, 22, 25),
                                        (row[1], "going on, from behind", off, 15, 205),
                                        (row[2], "closed, from behind", lid, 12, 205),
                                        (row[3], "fully open, from the front", turn(lid, 104.5), 30, 25)):
            render(ax, what, [(bottom, BOX), (m, LID)], elev, azim, 800)
    fig.tight_layout()
    fig.savefig(OUT / "pairs.png", dpi=65)
    plt.close(fig)


def picture_sections() -> None:
    fig, axes = plt.subplots(len(PAIRS), 6, figsize=(26, 5.4 * len(PAIRS)))
    for row, (name, p) in zip(axes, PAIRS.items()):
        (bottom, lid), i = build(p), p[0].insertion_angle
        for k, (who, h, at) in enumerate((("A", p[0], -APART), ("B", p[1], APART))):
            x = at + h.x_ear + 0.03
            for j, (what, m) in enumerate(((f"going on, {i:.1f}°", go(turn(lid, i), 3.6, p[0].way_out)), ("closed", lid),
                                           ("fully open", turn(lid, 104.5)))):
                ax = row[3 * k + j]
                pair(ax, side(bottom, x), side(m, x))
                ax.set(xlim=(-8, 11.5), ylim=(-8, 13.5), aspect="equal")
                ax.axis("off")
                ax.set_title((f"{name.replace('_', ' ')}\n" if k + j == 0 else "") + f"{who}: {what}", fontsize=15)
    fig.tight_layout()
    fig.savefig(OUT / "sections.png", dpi=60)
    plt.close(fig)


def main() -> None:
    OUT.mkdir(parents=True, exist_ok=True)
    for name, p in PAIRS.items():
        print(f"{name}: lid goes on at {p[0].insertion_angle:.1f}; " + ", ".join(
            f"{k} slot {h.slot_lean:.1f} flats {h.slot_lean + h.insertion_angle:.1f}" for k, h in zip("AB", p)))
        for part, m in zip(("bottom", "lid"), build(p)):
            export(m if part == "bottom" else m.rotate((180, 0, 0)), OUT / f"{name}_{part}.stl")
    with ProcessPoolExecutor(2) as pool:
        for one in [pool.submit(picture_3d), pool.submit(picture_sections)]:
            one.result()


if __name__ == "__main__":
    main()
