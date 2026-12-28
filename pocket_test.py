"""Test print of pockets without hexagonal plugs. See NEXT_TEST.md.

  uv run --all-groups pocket_test.py                    build, check and export to case/pocket_test/; plate.3mf has all parts
  uv run --all-groups pocket_test.py snap=0.3 rim=1.0   the same with another snap of the hinge's flats, or rim of the lid
  uv run --all-groups pocket_test.py draw               pictures of it: test.png and pockets.png

It is the small case of hinge_latch_test.py, with three pockets of the case of grid_case.py: as deep and as wide as there, with
the same spring fingers. What differs from that case is on trial: the pockets have a flat floor, without a plug.

A firmer snap of the hinges' flats and a thicker rim of the lid are to be tried here too. Their values are not chosen yet,
so without snap= and rim= they are those of that case.
"""
import sys
from dataclasses import dataclass, replace
from functools import cached_property
from pathlib import Path

import matplotlib.pyplot as plt

import flexure
from full_case import Tool, make, union
from full_case_draw import BOX, TOOL, render
from grid_case import GridCase, check_halves, check_rims
from hinge_draw import LID, draw
from hinge_flats import Check, show
from hinge_latch_test import HingeLatchTest, picture
from next_test import plate, putting_on

OUT = Path(__file__).parent / "case" / "pocket_test"


@dataclass(frozen=True)
class PocketTest(HingeLatchTest):
    """Settings in mm."""
    depth: float = 42.0         # so that the lid goes on with the sockets in
    plugs: bool = False
    # Name in grid_layout.py, and the middle of its pocket. The large one only fits between the hinges.
    pockets: tuple[tuple[str, float, float], ...] = (
        ("6mm socket", -20.6, 20.0), ("15mm socket", 0.0, 22.8), ("4.5mm socket", 20.6, 20.0))

    @cached_property
    def tools(self) -> list[Tool]:
        things = {t.name: t for t in self.drawn.things}
        out = []
        for name, x, y in self.pockets:
            void = things[name].void
            assert void is not None
            x0, y0, x1, y1 = void.bounds
            out.append(self.tool(things[name].at(x + self.length / 2 - (x0 + x1) / 2, y - (y0 + y1) / 2)))
        return out

    @cached_property
    def places(self) -> dict[str, list[float]]:
        return flexure.place(self)


def same_pockets(c: PocketTest) -> list[Check]:
    """Are the pockets those of the real case, but for the plugs?"""
    real, out = {t.name: t for t in GridCase().tools}, []
    for t in c.tools:
        a, b = t.void.bounding_box(), real[t.name].void.bounding_box()
        off = max(abs((a[i + 3] - a[i]) - (b[i + 3] - b[i])) for i in range(3)) + abs(a[2] - b[2])
        # A plain cylinder: as much void at the floor as further up.
        low, high = (t.void.slice(z).area() for z in (a[2] + 0.1, -0.5))
        out.append(Check(f"{t.name}: pocket as in the real case, with a flat floor", off < 0.01 and abs(low - high) < 0.01,
                         f"{a[3] - a[0]:.1f} mm wide, {-a[2]:.1f} deep, {a[5]:.1f} above the parting plane"))
    return out


def pocket_picture(c: PocketTest, path: Path) -> None:
    fig = plt.figure(figsize=(22, 15))
    grid = fig.add_gridspec(2, 2, height_ratios=(1.15, 1))
    render(fig.add_subplot(grid[0, 0]), "The bottom", [(c.slotted, BOX), (c.springs, flexure.FINGER)], 62, 0, 1200)
    across = fig.add_subplot(grid[0, 1])
    y = c.pockets[0][2]
    for m, color in ((c.slotted, BOX), (c.springs, flexure.FINGER), (c.lid, LID), (union([t.real for t in c.tools]), TOOL)):
        draw(across, m.translate((0, -y, 0)).rotate((-90, 0, 0)).slice(0), color)
    across.set_title(f"Cut through the small pockets, {y:g} mm from the front: " + ", ".join(n.split()[0] for n, _, _ in c.pockets), fontsize=14)
    ax, rim = fig.add_subplot(grid[1, :]), c.shadow.rim
    # At the side of the case, in front of the hinges.
    for m, color in ((c.bottom, BOX), (c.lid, LID)):
        draw(ax, m.translate((0, -8, 0)).rotate((-90, 0, 0)).slice(0), color)
    side = c.length / 2
    ax.set(xlim=(side - 5, side + 0.6), ylim=(-3, 4))
    ax.set_title(f"Rim of the lid: {rim:g} mm, {c.shadow.ledge - rim:.1f} mm from the bottom", fontsize=14)
    ax.set_aspect("equal")
    across.set_aspect("equal")
    across.autoscale_view()
    fig.tight_layout()
    fig.savefig(path, dpi=70)
    plt.close(fig)


def main() -> None:
    OUT.mkdir(parents=True, exist_ok=True)
    if sys.argv[1:] == ["draw"]:
        picture(PocketTest(), OUT)
        pocket_picture(PocketTest(), OUT / "pockets.png")
        return
    case = PocketTest()
    for name, value in (a.split("=") for a in sys.argv[1:]):
        if name == "snap":
            case = replace(case, hinge=replace(case.hinge, flats_overlap=float(value)))
        elif name == "rim":
            case = replace(case, shadow=replace(case.shadow, rim=float(value)))
        else:
            raise SystemExit(f"unknown setting {name!r}; there are: snap, rim")
    make(case, OUT)
    plate(case, OUT / "plate.3mf")
    if not show([*same_pockets(case), *check_halves(case), *check_rims(case), *flexure.check(case), *putting_on(case)]):
        raise SystemExit("some checks failed")


if __name__ == "__main__":
    main()
