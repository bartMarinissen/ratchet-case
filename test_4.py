"""test-4: coupons to measure what one closed hinge holds, with nothing else holding the lid. See tests/test-4/.

  uv run test_4.py               build, check and export to tests/test-4/, with a picture of how to hang it

Hang the bottom from a cord through its hole, hang weights from the hole in the lid. Both holes lie 1 mm behind the
hinge's axis, so the weight keeps the lid shut instead of levering it open.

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

OUT = Path(__file__).parent / "tests" / "test-4"
VERSIONS: dict[str, Hinge] = {
    "existing": Hinge(),
    "one_flat": OneFlat(slot_lean=42, insertion_angle=30, open_angle=115),
}
EYE_Y = 1.0             # the pull runs this far behind the axis
EYE_R = 3.0             # for a cord of up to 5 mm
LID_EYE_Z, BOTTOM_EYE_Z = 15.0, -15.0
FRONT = -14.0           # front face; the lid leans on the bottom there
EYE_WALL = 7.0          # from a hole's middle to the outside
REAR = 8.0              # rear face, away from the hinge: gives the holes enough wall


def half_width(h: Hinge) -> float:
    return h.x_end + 1.6


def bottom(h: Hinge) -> Manifold:
    w, r, low = half_width(h), h.radius, BOTTOM_EYE_Z - EYE_WALL
    outline = [(FRONT, 0.0), (FRONT, -9.0), (-7.0, low), (REAR, low), (REAR, -13.0), (r, -9.0), (r, 0.0)]
    eye = rod(EYE_R, -w - 1, w + 1).translate((0, EYE_Y, BOTTOM_EYE_Z))
    return h.cut_bottom(along_x(outline, -w, w)) - eye


def lid(h: Hinge) -> Manifold:
    w, r = half_width(h), h.radius
    top = LID_EYE_Z + EYE_WALL
    outline = [(r, 0.0), (r, 9.0), (REAR, 13.0), (REAR, top), (-7.0, top), (FRONT, 9.0), (FRONT, 0.0)]
    m = along_x(outline, -w, w) - h.bevel(1)
    # Only the room the ears need once the lid is on: nothing is cut away for going in.
    m = m - both(rod(r + h.radial_gap, h.x_knuckle, h.x_end + h.end_gap)) + h.knuckle + h.cones
    eye = rod(EYE_R, -w - 1, w + 1).translate((0, EYE_Y, LID_EYE_Z))
    # Near the hinge the faces stay apart: the lid rests on the last 3 mm in front.
    return m - eye - box(-w - 1, w + 1, FRONT + 3, -h.knuckle_r - h.radial_gap - 2, -1, 0.2)


def check(h: Hinge, b: Manifold, m: Manifold) -> list[Check]:
    def hit(p: Manifold) -> float:
        return float((p ^ b).volume())
    tilted = turn(m, h.insertion_angle)
    way = [hit(h.along_slot(tilted, d)) for d in np.arange(0, 60, 0.5)]
    shut = max(hit(turn(m, a)) for a in np.arange(0, h.insertion_angle + 1, 2.5))
    return [Check("each part is one solid", len(b.decompose()) == 1 and len(m.decompose()) == 1, ""),
            Check("turning shut, nothing touches", shut < 0.02, f"at most {shut:.3f} mm3"),
            Check("goes in, but for the snap", max(way[8:]) < 0.02 and max(way) < 2, f"at most {max(way):.2f} mm3 in the snap, {max(way[8:]):.3f} before it")]


def picture(h: Hinge, path: Path) -> None:
    b, m = bottom(h), lid(h)
    fig, ax = plt.subplots(figsize=(8, 13))
    cord, x = "#7a2fb5", h.x_ear + 1
    # The bottom on top, so everything is drawn upside down.
    draw(ax, side(b, x).rotate(180), BOTTOM)
    draw(ax, side(m, x).rotate(180), "#8db4dc")
    ax.plot([-EYE_Y] * 2, [-BOTTOM_EYE_Z, 36], color=cord, lw=4, zorder=7)
    ax.plot([-EYE_Y] * 2, [-LID_EYE_Z, -30], color=cord, lw=4, zorder=7)
    ax.plot([-13, 13], [36, 36], color="#555", lw=12, solid_capstyle="butt")
    ax.add_patch(Rectangle((-EYE_Y - 9, -43), 18, 13, fc="#444", ec="k", zorder=5))
    ax.text(-EYE_Y, -36.5, "weights", color="w", ha="center", va="center", fontsize=20, zorder=6)
    ax.text(17, 8, "bottom", fontsize=20, va="center")
    ax.text(17, -8, "lid", fontsize=20, va="center")
    ax.set(xlim=(-16, 32), ylim=(-44, 38), aspect="equal")
    ax.axis("off")
    fig.savefig(path, dpi=80, bbox_inches="tight")
    plt.close(fig)


def size(m: Manifold) -> str:
    b = m.bounding_box()
    return " x ".join(f"{b[i + 3] - b[i]:.0f}" for i in range(3))


def main() -> None:
    matplotlib.use("Agg")
    OUT.mkdir(parents=True, exist_ok=True)
    good = True
    for name, h in VERSIONS.items():
        b, m = bottom(h), lid(h)
        export(b, OUT / f"{name}_bottom.stl")
        export(m.rotate((180, 0, 0)), OUT / f"{name}_lid.stl")
        print(f"{name}: {(b.volume() + m.volume()) * 1.27e-3:.0f} g of solid PETG, bottom {size(b)}, lid {size(m)} mm")
        good &= show(check(h, b, m))
    picture(VERSIONS["existing"], OUT / "setup.png")
    if not good:
        raise SystemExit("some checks failed")


if __name__ == "__main__":
    main()
