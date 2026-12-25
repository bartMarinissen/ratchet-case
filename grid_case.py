"""The case of 2 x 6 gridfinity cells: the layout of grid_layout.py, built as in full_case.py.

  uv run --all-groups grid_case.py              build, check and export to case/grid/
  uv run --all-groups grid_case.py draw         pictures of it: case.png and sections.png
  uv run --all-groups grid_case.py rounding     how far the outside edges can be rounded

Same hinges and latch, a higher bottom and lid, lower sockets, thinner walls, smaller labels.
"""
import sys
from dataclasses import dataclass, field
from functools import cached_property
from pathlib import Path

import numpy as np
from build123d import Rot
from manifold3d import Manifold

import full_case_draw
import full_case_rounding
import inventory as inv
import parts
from full_case import Case, Tool, centred, make, solid, union
from grid_layout import GridPlan, Layout, build, ratchet
from hinge_layout import Thing
from hinge_shapes import box
from latch_catch import CatchLatch
from layout import CLR, FINGER_DOWN, GRAB

OUT = Path(__file__).parent / "case" / "grid"


@dataclass(frozen=True)
class GridCase(Case):
    """Settings in mm."""
    # The same radius for all outside edges; "grid_case.py rounding" shows what would fit.
    corner: float = 4.0
    round_bottom: float = 4.0
    pillow_bottom: float = 4.0
    round_lid: float = 4.0
    pillow_lid: float = 4.0
    text_proud: float = 0.0         # flush
    relief: float = 0.0
    finger_in_lid: bool = False
    lead_in: float = 1.0
    grab: float = 8.0               # lower than in Case: the pockets in the lid need less room to turn
    disk_up: float = GRAB           # how far the driver disk's void reaches above the parting plane
    text: float = GridPlan.text
    wall: float = GridPlan.wall - 0.05
    lid_wall: float = 0.7           # only at the parting plane, where the pockets are widest
    side_wall: float = GridPlan.wall - 0.05
    label_gap: float = GridPlan.label_gap - 0.05
    finger_chamfer: float = 1.0
    finger_round: float = 2.0       # radius of the finger cutout's front and rear rims
    adapter_up: float = 6.0         # how far the adapter's void reaches above the parting plane
    grid: GridPlan = GridPlan()
    latch: CatchLatch = field(default_factory=lambda: CatchLatch(bottom_height=30, lid_height=13))

    @cached_property
    def drawn(self) -> Layout:
        return build(self.grid)

    @cached_property
    def planned(self) -> tuple[list[Thing], list[Thing], tuple[float, float, float, float], float, float]:
        # From the middle of these bounds the ratchet's shaft is wider; the cutout itself is finger_cut.
        neck = ratchet(self.grid)[1]
        return self.drawn.things, self.drawn.hardware, (neck - 6, 0.0, neck, 1.0), self.grid.length, self.grid.depth

    @cached_property
    def finger_cut(self) -> Manifold:
        cut, = self.drawn.cuts
        assert cut.void is not None
        x0, y0, x1, y1 = cut.void.bounds
        c, half = self.finger_chamfer, self.length / 2

        def within(dx: float, dy: float, dz: float) -> Manifold:
            return box(x0 - half + dx, x1 - half - dx, y0 + dy, y1 - dy, dz - FINGER_DOWN, 5 - dz)      # open at the top

        def outline(z: float) -> Manifold:
            """A thin slice at this height, with the rims rounded outward."""
            wider = r - float(np.sqrt(max(r ** 2 - (z + r) ** 2, 0)))
            corners = [box(x0 - half + dx, x1 - half - dx, y0 - wider + dy, y1 + wider - dy, z, z + 0.001)
                       for dx, dy in ((0, c), (c, 0))]
            return Manifold.batch_hull(corners)
        r = self.finger_round
        slices = [outline(r * (float(np.sin(a)) - 1)) for a in np.linspace(0, np.pi / 2, 25)]
        slices.append(slices[-1].translate((0, 0, 5)))
        rims = [Manifold.batch_hull([a, b]) for a, b in zip(slices, slices[1:])]
        return union([Manifold.batch_hull([within(0, c, c), within(c, 0, c), within(c, c, 0)]), *rims])

    def tool(self, t: Thing) -> Tool:
        """The disk stands on its edge, the adapter on its end, and the extender's thick end is on the right."""
        if t.name not in ("driver disk", "extender", "adapter"):
            return super().tool(t)
        assert t.void is not None
        b = t.void.bounds
        x, y = (b[0] + b[2]) / 2 - self.length / 2, (b[1] + b[3]) / 2
        step: float | None = None       # in x: the upper part is convex on both sides of it
        shift = 0.0                     # as in Case.tool
        if t.name == "driver disk":
            void, real = (solid(Rot(90, 0, 0) * parts.disc(inv.DISC, clr=c)) for c in (CLR, 0.0))
            void = void.translate((0, 0, self.disk_up - void.bounding_box()[5]))
            x0, y0, low, x1, y1, high = void.bounding_box()
            real = real.translate((0, 0, low - real.bounding_box()[2]))
            # In the bottom it is open straight up from the disk's middle.
            void += box(x0, x1, y0, y1, (low + high) / 2, 0)
        elif t.name == "adapter":
            void, real = (solid(Rot(0, -90, 0) * parts.reducer(inv.REDUCER, clr=c)) for c in (CLR, 0.0))
            void = void.translate((0, 0, self.adapter_up - void.bounding_box()[5]))
            real = real.translate((0, 0, self.adapter_up - CLR / 2 - real.bounding_box()[5]))
        else:
            e = inv.EXTENSION
            void, real = (solid(parts.extension(e, clr=c)) for c in (CLR, 0.0))
            void, real = (m.translate((0, 0, -m.bounding_box()[5] / 2)) for m in (void, real))
            step, shift = x + e["length"] / 2 - e["female_len"], CLR / 4
        void, real = centred(void, x, y), centred(real, x + shift, y)
        up = void.trim_by_plane((0, 0, 1), 0)
        halves = [up] if step is None else [up.trim_by_plane((1, 0, 0), step), up.trim_by_plane((-1, 0, 0), -step)]
        return Tool(t.name, void, real, [p.hull() for p in halves])


def main() -> None:
    if sys.argv[1:] == ["rounding"]:
        full_case_rounding.study(GridCase())
    elif sys.argv[1:] == ["draw"]:
        full_case_draw.pictures(GridCase(), [
            ("Middle hinge, latch", 4.5), ("Driver disk, 1/2\"", -14.0),
            ("Ratchet head, chamfered pockets", 56.0), ("Beside the hinges, round edges", 96.0)], OUT)
    else:
        make(GridCase(), OUT)


if __name__ == "__main__":
    main()
