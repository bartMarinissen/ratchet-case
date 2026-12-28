"""The first test print: a small case that collects what was on trial. Printed; what was tested, and the results: NEXT_TEST.md.

  uv run --all-groups next_test.py              build, check and export to case/next_test/; plate.3mf has all parts
  uv run --all-groups next_test.py length=80    the same with other settings
  uv run --all-groups next_test.py draw         pictures of it: test.png, fingers.png and side.png

It is the small case of hinge_latch_test.py, so it follows the case of grid_case.py: hinges, air between the halves,
shadow line, heights and round edges. Only what is on trial is different, and is set here:

1. The latch of latch_test.py.
2. The spring fingers of flexure.py, in a pocket for a socket of 10 mm and one of 14 mm. Two more are on the sides of the
   case, where they are easy to get at: all of it on the left, in a pocket that is cut open on the right.
3. The hinge of hinge_flats.py. That one is not set here: it is new, but the cases have it already.
"""
import sys
from dataclasses import dataclass, field, replace
from functools import cached_property
from pathlib import Path
from typing import NamedTuple

import lib3mf
import matplotlib.pyplot as plt
import numpy as np
from manifold3d import Manifold

import flexure
import parts
from full_case import Tool, as_printed, centred, make, solid, union
from full_case_draw import BOX, INK, render
from grid_case import check_halves, check_rims
from hinge_flats import Check, show
from hinge_latch_test import HingeLatchTest, picture
from hinge_shapes import box, turn
from latch_catch import CatchLatch
from latch_test import LatchTest, catching
from layout import CLR

OUT = Path(__file__).parent / "case" / "next_test"


class Socket(NamedTuple):
    """One to test with, in mm. Only for this print: inventory.py has those the case is for."""
    name: str
    nominal: float
    across: float       # outside
    high: float         # with deep, this decides how far its pocket goes into the lid
    deep: float         # from the face of the bottom to the pocket's floor
    x: float            # of the pocket's middle
    y: float


@dataclass(frozen=True)
class NextTest(HingeLatchTest):
    """Settings in mm."""
    latch: CatchLatch = field(default_factory=LatchTest)
    # The large pocket only fits between the hinges.
    sockets: tuple[Socket, ...] = (Socket("14mm socket", 14.0, 19.8, 20.66, 18.2, 0.0, 22.4),
                                   Socket("10mm socket", 10.0, 13.8, 20.66, 13.0, -19.7, 19.5))
    side_y: float = 20.0            # of the fingers on both sides
    # The one on the left is in a recess that shows all of it, and is open at the top.
    side_deep: float = 2.9          # its foot needs 2.7
    side_wide: float = 18.0         # at the back; it widens towards the outside, at 45 degrees

    @cached_property
    def tools(self) -> list[Tool]:
        """As Case.tool makes them, but of these sockets."""
        out = []
        for s in self.sockets:
            void, real = (centred(solid(parts.socket(s.across, s.nominal, 6, s.high, clr=c)), s.x, s.y).translate((0, 0, -s.deep))
                          for c in (CLR, 0.0))
            out.append(Tool(s.name, void, real, [void.trim_by_plane((0, 0, 1), 0).hull()]))
        return out

    @cached_property
    def lead_ins(self) -> dict[str, Manifold]:
        """No deeper than the pocket itself: a socket that hardly sticks out has a shallow one in the lid."""
        tops = {t.name: t.void.bounding_box()[5] for t in self.tools}
        return {k: v.trim_by_plane((0, 0, -1), -tops[k.split(",")[0]]) for k, v in super().lead_ins.items()}

    @cached_property
    def places(self) -> dict[str, list[float]]:
        return flexure.place(self)

    def stand(self, s: flexure.Seat, angle: float) -> tuple[Manifold, Manifold]:
        """A slot and its finger, like FlexCase.put, but for a pocket that no tool is stored in."""
        f, sections = self.finger, self.sections(s)
        slot, finger = (m.translate((s.r, 0, s.up)).rotate((0, 0, angle)).translate((s.x, s.y, 0))
                        for m in (f.solid(sections[0], f.gap), f.solid(sections[1])))
        return slot, finger

    @cached_property
    def sides(self) -> dict[str, tuple[Manifold, Manifold, float]]:
        """What is taken away on each side, the finger, and where the wall is that it sticks out of.

        On the left the wall is flat, and the floor in front of it as low as the finger's root. On the right it is
        the pocket for 10 mm, without its peg, with its middle on the side of the case."""
        out, y, wide = self.length / 2, self.side_y, self.side_wide / 2
        wall = self.side_deep - out

        def layer(x: float) -> Manifold:
            more = wall - x
            return box(x, x + 0.001, y - wide - more, y + wide + more, self.level + self.finger.root, 1)
        recess = Manifold.batch_hull([layer(-out - 1), layer(wall - 0.001)])
        left, bare = self.stand(flexure.Seat("left", wall, y, 0, self.level, 0, 0), 0)
        like = self.seats["10mm socket"]
        pocket = Manifold.cylinder(1 - like.up, like.r, like.r, 256).translate((out, y, like.up))
        right, inside = self.stand(replace(like, x=out, y=y), 180)
        return {"left": (recess + left, bare, wall), "right": (pocket + right, inside, out - like.r)}

    @cached_property
    def slotted(self) -> Manifold:
        return super().slotted - union([room for room, _, _ in self.sides.values()])

    @cached_property
    def springs(self) -> Manifold:
        return super().springs + union([finger for _, finger, _ in self.sides.values()])


def putting_on(c: HingeLatchTest) -> list[Check]:
    """The latch is on the lid already when the lid goes on the hinges, and may hang down or be swung out."""
    h, rest = c.hinge, c.bottom + union([t.real for t in c.tools])
    hit, a = 0.0, 0.0
    for angle in np.arange(0, c.latch.swing, 20):
        there = turn(c.to_hinge(c.from_latch(turn(c.latch.latch, float(angle)))), h.insertion_angle)
        hit, a = max((hit, a), *(((c.from_hinge(h.along_slot(there, float(d))) ^ rest).volume(), float(angle)) for d in np.arange(0, 14, 0.5)))
    return [Check("lid goes on with the latch on it and the sockets in", hit < 0.05, f"{hit:.2f} mm3 in the way of the latch, worst at {a:g} deg")]


def on_the_sides(c: NextTest) -> list[Check]:
    """The fingers on the sides of the case, and what their recesses leave of the rest."""
    f, out = c.finger, []
    voids = union([t.void for t in c.tools] + [c.blocks[0] - c.plain[0]])
    slots = union([slot for made in c.fingers.values() for slot, _ in made])
    for name, (room, finger, wall) in c.sides.items():
        far, near = room.min_gap(voids, 6.0), room.min_gap(slots, 6.0)
        below = room.bounding_box()[2] + c.latch.bottom_height
        gap = finger.trim_by_plane((0, 0, 1), c.level + f.root + f.fillet + 0.2).min_gap(c.slotted, 1.0)
        x0, _, _, x1, _, _ = finger.trim_by_plane((0, 0, 1), c.level + 3).bounding_box()
        proud = wall - x0 if wall < 0 else x1 - wall
        outside = (finger - c.blocks[0]).volume()
        out += [Check(f"{name} side: walls to pockets, hinges and latch", far >= c.side_wall, f"{far:.2f} mm"),
                Check(f"{name} side: walls to the slots of other fingers", near >= c.slot_wall, f"{near:.2f} mm"),
                Check(f"{name} side: the case goes on below", below >= c.under, f"{below:.2f} mm"),
                Check(f"{name} side: gap around the finger", gap >= f.gap - 0.01, f"{gap:.2f} mm"),
                Check(f"{name} side: it sticks out as in a pocket", abs(proud + f.contact[0]) < 0.01, f"{proud:.2f} mm"),
                Check(f"{name} side: it stays inside the case's outline", outside < 1e-3, f"{outside:.3f} mm3 outside")]
    return out


def side_picture(c: NextTest, path: Path) -> None:
    fig, axes = plt.subplots(2, 3, figsize=(22, 16), width_ratios=(1.1, 1, 0.55))
    parts = [(c.slotted, BOX), (c.springs, flexure.FINGER)]
    for row, (name, what, way) in zip(axes, (("left", "all of the finger", -1), ("right", "in a pocket that is cut open", 1))):
        render(row[0], f"On the {name}: {what}", parts, 35, 50 * way, 900)
        render(row[1], f"From the {name}", parts, 0, 90 * way, 900)
        for m, color in parts:
            for p in m.translate((0, -c.side_y, 0)).rotate((-90, 0, 0)).slice(0).to_polygons():
                row[2].fill(*np.array(p).T, fc=color, ec=INK, lw=1)
        x = way * c.length / 2
        row[2].set(xlim=sorted((x + way, x - 12 * way)), ylim=(-31, 1), aspect="equal", title="Cut through the middle of it")
        row[2].axis("off")
    fig.tight_layout()
    fig.savefig(path, dpi=70)
    plt.close(fig)


def plate(c: HingeLatchTest, path: Path, gap: float = 10, middle: float = 90) -> None:
    """All parts in one file, behind each other on the bed. They stay separate objects, with their names.

    middle is that of the smallest bed it is for, from its corner. Most slicers centre it on their own bed.
    """
    model = lib3mf.get_wrapper().CreateModel()
    model.SetUnit(lib3mf.ModelUnit.MilliMeter)
    printed = as_printed(c)
    boxes = {name: m.bounding_box() for name, m in printed.items()}
    y = middle - (sum(b[4] - b[1] for b in boxes.values()) + gap * (len(boxes) - 1)) / 2
    for name, m in printed.items():
        b = boxes[name]
        whole = m.translate((middle - (b[0] + b[3]) / 2, y - b[1], 0)).to_mesh()
        y += b[4] - b[1] + gap
        part = model.AddMeshObject()
        part.SetName(name)
        part.SetGeometry([lib3mf.Position(tuple(p)) for p in whole.vert_properties[:, :3].tolist()],
                         [lib3mf.Triangle(tuple(t)) for t in whole.tri_verts.tolist()])
        model.AddBuildItem(part, lib3mf.get_wrapper().GetIdentityTransform())
    model.QueryWriter("3mf").WriteToFile(str(path))


def main() -> None:
    OUT.mkdir(parents=True, exist_ok=True)
    if sys.argv[1:] == ["draw"]:
        picture(NextTest(), OUT)
        flexure.picture(NextTest(), OUT / "fingers.png")
        side_picture(NextTest(), OUT / "side.png")
        return
    settings = {k: float(v) for k, v in (a.split("=") for a in sys.argv[1:])}
    case = replace(NextTest(), **settings)      # type: ignore[arg-type]
    make(case, OUT)
    plate(case, OUT / "plate.3mf")
    if not show([*check_halves(case), *check_rims(case), *catching(case.latch), *flexure.check(case), *putting_on(case), *on_the_sides(case)]):
        raise SystemExit("some checks failed")


if __name__ == "__main__":
    main()
