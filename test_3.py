"""test-3: test-2 again, with fingers that come loose and a hinge that turns more easily. See tests/test-3/.

  uv run --all-groups test_3.py                    build, check and export to tests/test-3/; plate.3mf has all parts
  uv run --all-groups test_3.py draw               pictures of it: test.png and pockets.png

What differs from test_2.py is on trial, and is set here:

1. More room around the spring fingers, in front and at the sides. They are in the same places, with thinner walls in between.
2. Sharper cones in the hinges, so they rub at their points, near the axis, and not all over.
"""
import sys
from dataclasses import dataclass
from functools import cached_property
from pathlib import Path

import lib3mf
import numpy as np
from manifold3d import Manifold

import flexure
import hinge_flats
from full_case import as_printed, make
from grid_case import check_halves, check_rims
from hinge_flats import Check, Hinge
from hinge_latch_test import picture
from hinge_shapes import rod
from test_1 import plate, putting_on
from test_2 import Test2, as_real, pocket_picture

OUT = Path(__file__).parent / "tests" / "test-3"


@dataclass(frozen=True)
class Test3(Test2):
    """Settings in mm and degrees."""
    hinge: Hinge = Hinge(flats_overlap=0.3, cone_angle=88)      # instead of 89
    finger: flexure.Finger = flexure.Finger(gap=0.28)           # instead of 0.2

    @cached_property
    def places(self) -> dict[str, list[float]]:
        """Those of test-2."""
        return {name: [45, 135, 225, 315] for name, _, _ in self.pockets}


def barrels(c: Test3) -> list[Manifold]:
    """Cylinders that are exactly the barrels of the lid, between the cones, for the lid as it is printed."""
    h = c.hinge
    return [c.from_hinge(rod(h.knuckle_r, -h.x_knuckle, h.x_knuckle), x).rotate((180, 0, 0)).translate((0, c.depth, c.latch.lid_height))
            for x in c.hinge_xs]


def add_barrels(c: Test3, plain: Path, path: Path) -> None:
    """The plate again, with the barrels as parts of their own, grouped with the lid: to be made modifiers in the slicer."""
    model = lib3mf.get_wrapper().CreateModel()
    model.QueryReader("3mf").ReadFromFile(str(plain))
    here = lib3mf.get_wrapper().GetIdentityTransform()
    meshes, items = model.GetMeshObjects(), model.GetBuildItems()
    while meshes.MoveNext():
        lid = meshes.GetCurrentMeshObject()
        if lid.GetName() == "lid":
            break
    group = model.AddComponentsObject()
    group.SetName("lid with barrels")
    group.AddComponent(lid, here)
    # From where as_printed() has the lid to where it is on the plate.
    at, was = np.min([list(v.Coordinates) for v in lid.GetVertices()], axis=0), as_printed(c)["lid"].bounding_box()[:3]
    for i, barrel in enumerate(barrels(c), 1):
        whole, mesh = barrel.translate(tuple(at - was)).to_mesh(), model.AddMeshObject()
        mesh.SetName(f"barrel {i}")
        mesh.SetGeometry([lib3mf.Position(tuple(p)) for p in whole.vert_properties[:, :3].tolist()],
                         [lib3mf.Triangle(tuple(t)) for t in whole.tri_verts.tolist()])
        group.AddComponent(mesh, here)
    while items.MoveNext():
        if items.GetCurrent().GetObjectResourceID() == lid.GetResourceID():
            model.RemoveBuildItem(items.GetCurrent())
            break
    model.AddBuildItem(group, here)
    model.QueryWriter("3mf").WriteToFile(str(path))


def inside(c: Test3) -> Check:
    """So they change nothing about the shape, also when they are not made modifiers."""
    lid = as_printed(c)["lid"]
    out = max((b - lid).volume() for b in barrels(c))
    return Check("the barrels in plate_cylinders.3mf are inside the lid", out < 0.01, f"{out:.3f} mm3 sticks out")


def main() -> None:
    OUT.mkdir(parents=True, exist_ok=True)
    case = Test3()
    if sys.argv[1:] == ["draw"]:
        picture(case, OUT)
        pocket_picture(case, OUT / "pockets.png")
        return
    if sys.argv[1:]:
        raise SystemExit("there is only draw")
    make(case, OUT)
    plate(case, OUT / "plate.3mf")
    add_barrels(case, OUT / "plate.3mf", OUT / "plate_cylinders.3mf")
    if not show_all(case):
        raise SystemExit("some checks failed")


def show_all(case: Test3) -> bool:
    return hinge_flats.show([*as_real(case), *check_halves(case), *check_rims(case), *flexure.check(case), *putting_on(case),
                             *hinge_flats.check(case.hinge), inside(case)])


if __name__ == "__main__":
    main()
