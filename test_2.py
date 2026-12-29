"""test-2: test print of pockets without hexagonal plugs. See tests/test-2/.

  uv run --all-groups test_2.py                    build, check and export to tests/test-2/; plate.3mf has all parts
  uv run --all-groups test_2.py snap=0.4 rim=1.0   the same with another snap of the hinges' flats, or rim of the lid
  uv run --all-groups test_2.py draw               pictures of it: test.png and pockets.png

It is the small case of hinge_latch_test.py, with three pockets of the case of grid_case.py: as deep and as wide as there, with
the same spring fingers. What differs from that case is on trial, and is set here:

1. The pockets have a flat floor, without a plug.
2. The flats of the hinges snap more.
3. The rim of the lid is thicker, so there is less room between it and the bottom. The ledge below it is the same.
4. In one of the small pockets the fingers are higher.
"""
import sys
from dataclasses import dataclass, replace
from functools import cached_property
from pathlib import Path

import lib3mf
import matplotlib.pyplot as plt
import numpy as np

import flexure
from full_case import Tool, as_printed, make
from full_case_draw import BOX, TOOL, render
from grid_case import GridCase, check_halves, check_rims
from hinge_draw import LID, draw
from hinge_flats import Check, Hinge, show
from hinge_latch_test import HingeLatchTest, picture
from hinge_shapes import rod
from test_1 import plate, putting_on
from shadow_line import ShadowLine

OUT = Path(__file__).parent / "tests" / "test-2"


@dataclass(frozen=True)
class Test2(HingeLatchTest):
    """Settings in mm."""
    depth: float = 42.0         # so that the lid goes on with the sockets in
    plugs: bool = False
    hinge: Hinge = Hinge(flats_overlap=0.3)     # instead of 0.2
    shadow: ShadowLine = ShadowLine(rim=0.9)    # instead of 0.8
    # The fingers in this pocket are higher by this much. Their lower part would then be in the socket's way, so they are tilted.
    raised: str = "4.5mm socket"
    raise_by: float = 3.0
    raise_tilt: float = 2.0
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
    def seats(self) -> dict[str, flexure.Seat]:
        out = dict(super().seats)
        s = out[self.raised]
        out[self.raised] = replace(s, up=s.up + self.raise_by, floor=s.floor - self.raise_by, tilt=self.raise_tilt)
        return out

    @cached_property
    def places(self) -> dict[str, list[float]]:
        return flexure.place(self)


def as_real(c: Test2) -> list[Check]:
    """Are heights, pockets and fingers those of the real case, but for what is on trial?"""
    grid = GridCase()
    real, out = {t.name: t for t in grid.tools}, []
    highs = [[m.blocks[1].bounding_box()[5], -m.blocks[0].bounding_box()[2]] for m in (c, grid)]
    out.append(Check("as high as the real case", highs[0] == highs[1], f"lid {highs[0][0]:g}, bottom {highs[0][1]:g}, together {sum(highs[0]):g} mm"))
    for t in c.tools:
        a, b = t.void.bounding_box(), real[t.name].void.bounding_box()
        off = max(abs((a[i + 3] - a[i]) - (b[i + 3] - b[i])) for i in range(3)) + abs(a[2] - b[2])
        # A plain cylinder: as much void at the floor as further up.
        low, high = (t.void.slice(z).area() for z in (a[2] + 0.1, -0.5))
        out.append(Check(f"{t.name}: pocket as in the real case, with a flat floor", off < 0.01 and abs(low - high) < 0.01,
                         f"{a[3] - a[0]:.1f} mm wide, {-a[2]:.1f} deep, {a[5]:.1f} above the parting plane"))
        up, was = c.seats[t.name].up, grid.seats[t.name].up
        wanted = c.raise_by if t.name == c.raised else 0.0
        out.append(Check(f"{t.name}: height of the fingers", abs(up - was - wanted) < 0.01,
                         f"{up - was:g} mm higher than in the real case, contact {-up - c.finger.contact[1]:.1f} mm below the bottom's face"))
    return out


def pocket_picture(c: Test2, path: Path) -> None:
    fig = plt.figure(figsize=(22, 17))
    grid = fig.add_gridspec(2, 6, height_ratios=(1, 1.1))
    render(fig.add_subplot(grid[0, :3]), "The bottom", [(c.slotted, BOX), (c.springs, flexure.FINGER)], 62, 0, 1200)
    ax, rim = fig.add_subplot(grid[0, 3:]), c.shadow.rim
    # At the side of the case, in front of the hinges.
    for m, color in ((c.bottom, BOX), (c.lid, LID)):
        draw(ax, m.translate((0, -8, 0)).rotate((-90, 0, 0)).slice(0), color)
    side = c.length / 2
    ax.set(xlim=(side - 5, side + 0.6), ylim=(-3, 4), aspect="equal")
    ax.set_title(f"Rim of the lid: {rim:g} mm, {c.shadow.ledge - rim:.1f} mm from the bottom", fontsize=14)
    for k, t in enumerate(c.tools):
        ax, s, r = fig.add_subplot(grid[1, 2 * k:2 * k + 2]), c.seats[t.name], c.seats[t.name].r + 6
        for m, color in ((c.slotted, BOX), (c.lid, LID), (t.real, TOOL), (c.springs, flexure.FINGER)):
            draw(ax, m.translate((-s.x, -s.y, 0)).rotate((0, 0, -c.places[t.name][0])).rotate((-90, 0, 0)).slice(0), color)
        ax.axhline(s.up + c.finger.contact[1], color="#c0392b", lw=1.5, ls="--")
        ax.set(xlim=(-r, r), ylim=(-31, 14), aspect="equal")
        ax.set_title(f"{t.name}, cut through its fingers\ncontact {-s.up - c.finger.contact[1]:.1f} mm below the face", fontsize=14)
    fig.tight_layout()
    fig.savefig(path, dpi=70)
    plt.close(fig)


def add_cylinders(c: Test2, plain: Path, path: Path, more: float = 1.0) -> None:
    """The plate again, with a cylinder around each barrel of the lid, more mm larger than the hinge. They are grouped with
    the lid, to be made modifiers in the slicer. Until then they are solid parts that would fill the hinges."""
    model = lib3mf.get_wrapper().CreateModel()
    model.QueryReader("3mf").ReadFromFile(str(plain))
    here = lib3mf.get_wrapper().GetIdentityTransform()
    meshes, items = model.GetMeshObjects(), model.GetBuildItems()
    lid = next(m for m in iter(lambda: meshes.GetCurrentMeshObject() if meshes.MoveNext() else None, None) if m.GetName() == "lid")
    group = model.AddComponentsObject()
    group.SetName("lid with cylinders")
    group.AddComponent(lid, here)
    # From where as_printed() has the lid to where it is on the plate.
    at, was = np.min([list(v.Coordinates) for v in lid.GetVertices()], axis=0), as_printed(c)["lid"].bounding_box()[:3]
    h = c.hinge
    for i, x in enumerate(c.hinge_xs, 1):
        barrel = c.from_hinge(rod(h.radius + more, -h.x_end - more, h.x_end + more), x)
        barrel = barrel.rotate((180, 0, 0)).translate((0, c.depth, c.latch.lid_height)).translate(tuple(at - was))
        whole, mesh = barrel.to_mesh(), model.AddMeshObject()
        mesh.SetName(f"cylinder {i}")
        mesh.SetGeometry([lib3mf.Position(tuple(p)) for p in whole.vert_properties[:, :3].tolist()],
                         [lib3mf.Triangle(tuple(t)) for t in whole.tri_verts.tolist()])
        group.AddComponent(mesh, here)
    while items.MoveNext():
        if items.GetCurrent().GetObjectResourceID() == lid.GetResourceID():
            model.RemoveBuildItem(items.GetCurrent())
            break
    model.AddBuildItem(group, here)
    model.QueryWriter("3mf").WriteToFile(str(path))


def main() -> None:
    OUT.mkdir(parents=True, exist_ok=True)
    if sys.argv[1:] == ["draw"]:
        picture(Test2(), OUT)
        pocket_picture(Test2(), OUT / "pockets.png")
        return
    case = Test2()
    for name, value in (a.split("=") for a in sys.argv[1:]):
        if name == "snap":
            case = replace(case, hinge=replace(case.hinge, flats_overlap=float(value)))
        elif name == "rim":
            case = replace(case, shadow=replace(case.shadow, rim=float(value)))
        else:
            raise SystemExit(f"unknown setting {name!r}; there are: snap, rim")
    make(case, OUT)
    plate(case, OUT / "plate.3mf")
    add_cylinders(case, OUT / "plate.3mf", OUT / "plate_cylinders.3mf")
    if not show([*as_real(case), *check_halves(case), *check_rims(case), *flexure.check(case), *putting_on(case)]):
        raise SystemExit("some checks failed")


if __name__ == "__main__":
    main()
