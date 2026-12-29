"""Printable coupons to measure what one hinge holds, with nothing else holding the lid.

  uv run hinge_pull_test.py      STLs and a picture in case/hinge_test_pull/

Straight up: hang the bottom from a cord through its hole, hang weights from the hole in the lid. Both holes lie 1 mm
behind the hinge's axis, so the weight keeps the lid shut instead of levering it open.
Forced open: clamp the bottom with its rear face on a table, the hinge past the edge, and hang the weight from the hole
in the arm, 80 mm from the axis.

Print both as they are saved: the way the halves of the case are printed.
"""
from __future__ import annotations

from pathlib import Path

import matplotlib
import matplotlib.pyplot as plt
import numpy as np
from manifold3d import CrossSection, Manifold
from matplotlib.axes import Axes
from matplotlib.patches import Rectangle

from hinge_draw import BOTTOM, draw, side
from hinge_flats import Check, Hinge, show
from hinge_one_flat import OneFlat
from hinge_shapes import along_x, both, box, export, go, rod, turn

OUT = Path("case/hinge_test_pull")
VERSIONS: dict[str, Hinge] = {
    "existing": Hinge(),
    "one_flat": OneFlat(slot_lean=42, insertion_angle=30, open_angle=115),
}
EYE_Y = 1.0             # the pull runs this far behind the axis
EYE_R = 4.5             # for a cord of up to 8 mm
LID_EYE_Z, BOTTOM_EYE_Z = 20.0, -34.0
ARM = 80.0              # from the axis to the weight that forces the lid open
REAR = 12.0             # rear face, away from the hinge: gives the holes enough wall


def half_width(h: Hinge) -> float:
    return h.x_end + 3


def bottom(h: Hinge) -> Manifold:
    w, r, f = half_width(h), h.radius, -24.0
    # The rear leans out below the hinge, clear of the lid when that is open.
    outline = [(f, 0.0), (f, -52.0), (REAR, -52.0), (REAR, -23.0), (r, -15.0), (r, 0.0)]
    eye = rod(EYE_R, -w - 1, w + 1).translate((0, EYE_Y, BOTTOM_EYE_Z))
    return h.cut_bottom(along_x(outline, -w, w)) - eye


def lid(h: Hinge) -> Manifold:
    w, r = half_width(h), h.radius
    top, arm, end = LID_EYE_Z + 9, 14.0, -ARM - 9
    outline = [(r, 0.0), (r, 11.0), (REAR, 19.0), (REAR, top), (-14.0, top), (-29.0, arm), (end, arm), (end, 0.0)]
    m = along_x(outline, -w, w) - h.bevel(1)
    # Only the room the ears need once the lid is on: nothing is cut away for going in.
    m = m - both(rod(r + h.radial_gap, h.x_knuckle, h.x_end + h.end_gap)) + h.knuckle + h.cones
    eye = rod(EYE_R, -w - 1, w + 1).translate((0, EYE_Y, LID_EYE_Z))
    hole = Manifold.cylinder(arm + 2, 3.5, 3.5, 64).translate((0, -ARM, -1))
    # The arm must not lie on the bottom's front edge; it rests on the last 4 mm.
    return m - eye - hole - box(-w - 1, w + 1, -20, -h.knuckle_r - h.radial_gap - 2, -1, 0.2)


def check(h: Hinge, b: Manifold, m: Manifold) -> list[Check]:
    def hit(p: Manifold) -> float:
        return float((p ^ b).volume())
    swing = max(hit(turn(m, a)) for a in np.arange(0, h.open_angle, 2.5))
    tilted = turn(m, h.insertion_angle)
    way = [hit(h.along_slot(tilted, d)) for d in np.arange(0, 40, 0.5)]
    past = hit(turn(m, h.open_angle + 2))
    return [Check("each part is one solid", len(b.decompose()) == 1 and len(m.decompose()) == 1, ""),
            Check("closed and turning, nothing touches", swing < 0.02, f"at most {swing:.3f} mm3"),
            Check("stops when fully open", past > 0.5, f"{past:.1f} mm3 in the way 2 deg further"),
            Check("goes in, but for the snap", max(way[8:]) < 0.02 and max(way) < 2, f"at most {max(way):.2f} mm3 in the snap, {max(way[8:]):.3f} before it")]


def picture(h: Hinge, path: Path) -> None:
    b, m = bottom(h), lid(h)
    fig, (left, right) = plt.subplots(1, 2, figsize=(19, 12), width_ratios=(1, 1.15))
    cord, blue, grey = "#7a2fb5", "#8db4dc", "#c9a26b"
    x = h.x_ear + 1

    def weight(ax: Axes, y: float, z: float, text: str) -> None:
        ax.add_patch(Rectangle((y - 13, z - 20), 26, 20, fc="#444", ec="k", zorder=5))
        ax.text(y, z - 10, text, color="w", ha="center", va="center", fontsize=17, zorder=6)

    # Hanging: the bottom on top, so everything is drawn upside down.
    draw(left, side(b, x).rotate(180), BOTTOM)
    draw(left, side(m, x).rotate(180), blue)
    left.plot([-EYE_Y] * 2, [-BOTTOM_EYE_Z, 82], color=cord, lw=4, zorder=7)
    left.plot([-EYE_Y] * 2, [-LID_EYE_Z, -62], color=cord, lw=4, zorder=7)
    left.plot([-22, 22], [82, 82], color="#555", lw=12, solid_capstyle="butt")
    weight(left, -EYE_Y, -62, "weights")
    left.set(xlim=(-32, 96), ylim=(-86, 96))
    left.set_title("Straight up: hang it upside down, lid closed", fontsize=19)

    # On the table: rear face down, base to the left.
    a = np.radians(90)
    lie = CrossSection.rotate
    draw(right, lie(side(b, x), -np.degrees(a)), BOTTOM)
    draw(right, lie(side(turn(m, h.open_angle), x), -np.degrees(a)), blue)
    right.add_patch(Rectangle((-110, -REAR - 8), 82, 8, fc=grey, ec="k"))
    right.annotate("", (-40, 24), (-40, 48), arrowprops={"arrowstyle": "-|>", "lw": 5, "color": "k", "mutation_scale": 30})
    right.text(-40, 50, "clamp", ha="center", fontsize=17)
    t = np.radians(h.open_angle)            # where the arm's hole is, then laid down
    y, z = -ARM * np.cos(t), ARM * np.sin(t)
    right.plot([z, z], [-y, -y - 45], color=cord, lw=4, zorder=7)
    weight(right, z, -y - 45, "weight")
    right.set(xlim=(-70, 100), ylim=(-100, 60))
    right.set_title("Forced open: clamped to a table, lid fully open", fontsize=19)
    for ax in (left, right):
        ax.set_aspect("equal")
        ax.axis("off")
    fig.tight_layout()
    fig.savefig(path, dpi=80, bbox_inches="tight")


def main() -> None:
    matplotlib.use("Agg")
    OUT.mkdir(parents=True, exist_ok=True)
    good = True
    for name, h in VERSIONS.items():
        b, m = bottom(h), lid(h)
        export(b, OUT / f"{name}_bottom.stl")
        export(m.rotate((180, 0, 0)), OUT / f"{name}_lid.stl")
        print(f"{name}: {(b.volume() + m.volume()) * 1.27e-3:.0f} g of solid PETG")
        good &= show(check(h, b, m))
    picture(VERSIONS["existing"], OUT / "setup.png")
    if not good:
        raise SystemExit("some checks failed")


if __name__ == "__main__":
    main()
