"""test-9: a block with the pocket for 15 mm, with fingers that stick out less and a chamfer. See tests/test-9/.

  uv run --all-groups test_9.py                    build, check and export to tests/test-9/, with a picture
"""
from dataclasses import dataclass
from functools import cached_property
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
from manifold3d import CrossSection

import flexure
from full_case_draw import BOX, INK, render
from grid_case import check_mouths
from hinge_flats import Check, show
from hinge_layout import Thing
from hinge_shapes import export
from test_7 import Block, Pocket

OUT = Path(__file__).parent / "tests" / "test-9"
SIDE = 31.5
NAME = "15mm socket"


@dataclass(frozen=True)
class One(Block):
    """The pocket as it is in the 2 x 6 case, in the middle of a square block."""
    pockets: tuple[Pocket, ...] = ((NAME, SIDE / 2, SIDE / 2, (47.5, 132.5, 227.5, 312.5)),)

    @cached_property
    def planned(self) -> tuple[list[Thing], list[Thing], tuple[float, float, float, float], float, float]:
        return [], [], (0.0, 0.0, 0.0, 0.0), SIDE, SIDE


def picture(c: One, path: Path) -> None:
    fig, (left, right) = plt.subplots(1, 2, figsize=(15, 9), width_ratios=(1.5, 1))
    render(left, "test-9", [(c.slotted, BOX), (c.springs, flexure.FINGER)], 50, 15, 1200)
    s = c.seats[NAME]
    for m, color in ((c.slotted, BOX), (c.springs, flexure.FINGER)):
        cut: CrossSection = m.translate((-s.x, -s.y, 0)).rotate((0, 0, -c.places[NAME][0])).rotate((-90, 0, 0)).slice(0)
        for p in sorted(cut.to_polygons(), key=lambda p: -abs(CrossSection([p]).area())):
            right.fill(*np.array(p).T, fc=color, ec=INK, lw=0.9)
    right.plot([s.r, s.r], [s.up + s.floor, 0], color="#c0392b", lw=1.4, ls=":")
    right.set(xlim=(s.r - 5, s.r + 4.5), ylim=(-30.5, 1), aspect="equal", title="Cut through a finger; dotted: the pocket's wall")
    right.axis("off")
    fig.tight_layout()
    fig.savefig(path, dpi=75)
    plt.close(fig)


def main() -> None:
    OUT.mkdir(parents=True, exist_ok=True)
    c = One()
    export(c.bottom, OUT / "piece.stl")
    x0, y0, z0, x1, y1, z1 = c.bottom.bounding_box()
    print(f"{x1 - x0:.1f} x {y1 - y0:.1f} x {z1 - z0:.1f} mm, {c.bottom.volume() / 1000:.0f} cm3")
    picture(c, OUT / "test.png")
    s = c.seats[NAME]
    finger = max(c.sections(s)[1].to_polygons(), key=len)
    out = -float(finger[finger[:, 1] > 3, 0].min())
    # The pocket itself, just below the chamfer and in the face.
    wide = [m.bounds()[2] - m.bounds()[0] for m in ((c.blocks[0] - c.slotted).slice(z) for z in (-c.mouth_deep - 0.01, -0.001))]
    checks = [Check("the finger sticks out 0.7 mm and is 8 mm wide", abs(out - 0.7) < 0.005 and abs(s.width - 8) < 0.01, f"{out:.3f} and {s.width:.2f} mm"),
              Check("the chamfer is 0.4 mm wide all around", abs(wide[1] - wide[0] - 0.8) < 0.01, f"{wide[0]:.2f} mm wide, {wide[1]:.2f} in the face")]
    if not show([*checks, *check_mouths(c), *flexure.check(c)]):
        raise SystemExit("some checks failed")


if __name__ == "__main__":
    main()
