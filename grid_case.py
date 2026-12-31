"""The case of 2 x 6 gridfinity cells: the layout of grid_layout.py, built as in full_case.py.

  uv run --all-groups grid_case.py              build, check and export to case/grid/: STLs, plate.3mf with solid hinge barrels, labels*.svg and lid_art*.svg to engrave
  uv run --all-groups grid_case.py labels       only what is engraved: the labels and the lid's top, with labels.png and lid_art.png
  uv run --all-groups grid_case.py draw         pictures of it: case.png, sections.png, top.png, fingers.png and fingers_top.png
  uv run --all-groups grid_case.py place        turn the spring fingers to where they fit, after a change of the layout
  uv run --all-groups grid_case.py rounding     how far the outside edges can be rounded

Same hinges, a longer latch, a higher bottom and lid, lower sockets, thinner walls, the labels of
grid_labels.py, the picture on the lid of grid_lid.py, and the spring fingers of flexure.py in the pockets.
"""
import re
import sys
from dataclasses import dataclass, field, replace
from functools import cached_property
from pathlib import Path
from typing import Any
from zipfile import ZIP_DEFLATED, ZipFile, ZipInfo

import lib3mf
import matplotlib.pyplot as plt
import numpy as np
from build123d import Rot
from manifold3d import CrossSection, Manifold
from matplotlib.patches import PathPatch
from matplotlib.path import Path as MplPath
from shapely.geometry import Polygon
from shapely.ops import unary_union

import flexure
import full_case_draw
import full_case_rounding
import grid_labels
import grid_lid
import inventory as inv
import parts
from full_case import Tool, as_printed, centred, make, solid, union
from grid_layout import GridPlan, Layout, build, problems, ratchet
from hinge_layout import Thing
from hinge_flats import Check, show
from hinge_shapes import both, box, rod
from latch_catch import CatchLatch, LongLatch
from shadow_line import ShadowLine
from layout import CLR, FINGER_DOWN, GRAB, TEXT_DEPTH

OUT = Path(__file__).parent / "case" / "grid"


@dataclass(frozen=True)
class GridCase(flexure.FlexCase):
    """Settings in mm."""
    # The same radius for all outside edges; "grid_case.py rounding" shows what would fit.
    corner: float = 4.0
    round_bottom: float = 4.0
    pillow_bottom: float = 4.0
    round_lid: float = 4.0
    pillow_lid: float = 4.0
    engraved: bool = True           # with a laser
    engraving: grid_labels.Labels = grid_labels.Labels()
    lid_art: grid_lid.Art = grid_lid.Art()
    text_proud: float = 0.0
    relief: float = 0.0
    finger_in_lid: bool = False
    lead_in: float = 1.0
    grab: float = 8.0               # lower than in Case: the pockets in the lid need less room to turn
    disk_up: float = GRAB           # how far the driver disk's void reaches above the parting plane
    wall: float = GridPlan.wall - 0.05
    lid_wall: float = 1.1           # only at the lid's face, where the pockets are widest
    side_wall: float = GridPlan.wall - 0.05
    finger_chamfer: float = 1.0
    finger_round: float = 2.0       # radius of the finger cutout's front and rear rims
    adapter_up: float = 7.75        # how far the adapter's void reaches above the parting plane; then it stands as high as the sockets
    # It stands on its stud, so the floor of the lower hole sets its height. The shoulder above that hole stays clear of it.
    # The fingers go up and down with the shoulder; higher than this the case gets thin above their slots.
    adapter_shoulder: float = -11.25
    adapter_finger: float = 4.8     # width of its fingers: a wider one does not fit beside the latch
    grid: GridPlan = GridPlan()
    shadow: ShadowLine = ShadowLine()
    latch: CatchLatch = field(default_factory=lambda: LongLatch(lid_height=13))

    @cached_property
    def drawn(self) -> Layout:
        return build(self.grid)

    @cached_property
    def planned(self) -> tuple[list[Thing], list[Thing], tuple[float, float, float, float], float, float]:
        # From the middle of these bounds the ratchet's shaft is wider; the cutout itself is finger_cut.
        neck = ratchet(self.grid)[1]
        return self.drawn.things, self.drawn.hardware, (neck - 6, 0.0, neck, 1.0), self.grid.length, self.grid.depth

    def has_fingers(self, name: str) -> bool:
        return name == "adapter" or super().has_fingers(name)

    @cached_property
    def seats(self) -> dict[str, flexure.Seat]:
        return {name: replace(s, width=self.adapter_finger) if name == "adapter" else s for name, s in super().seats.items()}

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
            void = void.trim_by_plane((0, 0, 1), real.bounding_box()[2])
            void += void.slice(0).extrude(-self.adapter_shoulder).translate((0, 0, self.adapter_shoulder))
        else:
            e = inv.EXTENSION
            void, real = (solid(parts.extension(e, clr=c)) for c in (CLR, 0.0))
            void, real = (m.translate((0, 0, -m.bounding_box()[5] / 2)) for m in (void, real))
            step, shift = x + e["length"] / 2 - e["female_len"], CLR / 4
        void, real = centred(void, x, y), centred(real, x + shift, y)
        up = void.trim_by_plane((0, 0, 1), 0)
        halves = [up] if step is None else [up.trim_by_plane((1, 0, 0), step), up.trim_by_plane((-1, 0, 0), -step)]
        return Tool(t.name, void, real, [p.hull() for p in halves])

    # ------------------------------------------------ labels
    @cached_property
    def marks(self) -> list[grid_labels.Mark]:
        return grid_labels.marks(self.engraving, self.drawn.things)

    @cached_property
    def labels(self) -> Manifold:
        """What is engraved, as if it went deep, for the pictures and checks."""
        loops = [p for m in self.marks for p in grid_labels.loops(m.dark)]
        return CrossSection(loops).translate((-self.length / 2, 0)).extrude(TEXT_DEPTH).translate((0, 0, -TEXT_DEPTH))

    def flat(self, m: Manifold, z: float) -> Any:
        """A cut at this height, where the layout has it."""
        out = Polygon()
        for p in m.slice(z).to_polygons():
            out = out.symmetric_difference(Polygon(p + [self.length / 2, 0]).buffer(0))
        return out

    @cached_property
    def face(self) -> Any:
        """Of the bottom, with only the pockets filled."""
        return self.flat(self.fitted[0], -0.01).difference(self.flat(self.finger_cut, -0.01))

    @cached_property
    def holed(self) -> Any:
        """The bottom's face as it is, with all holes."""
        return self.flat(self.bottom, -0.01)

    def check_labels(self) -> list[Check]:
        hinges = unary_union([t.void for t in self.drawn.hardware if t.name == "hinge"])
        return grid_labels.check(self.engraving, self.marks, self.face, hinges, self.holed)

    @cached_property
    def lid_top(self) -> Any:
        """The flat part of it, with whatever the hinges and the latch cut away."""
        return self.flat(self.lid, self.latch.lid_height - 0.002)

    @cached_property
    def lid_marks(self) -> list[grid_labels.Mark]:
        return grid_lid.draw(self.lid_art, [t for t in self.drawn.things if t.void is not None], self.lid_top)

    def write_labels(self, out: Path) -> None:
        """What is engraved, on the bottom's face and on the lid."""
        grid_labels.write(self.engraving, self.marks, self.flat(self.blocks[0], -9), self.holed, out)
        grid_lid.write(self.lid_art, self.lid_marks, self.flat(self.blocks[1], 5), self.lid_top, out)

    # ------------------------------------------------ air between the halves
    @property
    def air(self) -> float:
        return self.shadow.air

    @cached_property
    def fitted(self) -> tuple[Manifold, Manifold]:
        return self.shadow.bottom(self, self.plain[0]), self.shadow.lid(self, self.plain[1])

    @cached_property
    def lead_ins(self) -> dict[str, Manifold]:
        """Also where the pockets start in the lid's face, but not in the walls below it."""
        wall = box(-self.length, self.length, self.axis_y - self.shadow.behind, self.depth, -9, self.air)   # along the rear bevel
        c, low = self.lead_in, self.air
        open_below = self.blocks[1].slice(low) - self.fitted[1].slice(low - 0.01)
        out = {name: v - wall for name, v in super().lead_ins.items()}
        for name in list(out):
            mouth = self.lid_voids[name].slice(low + 0.001)
            if name == "ratchet":
                b, dia = mouth.bounds(), inv.RATCHET["head_dia"]
                mouth ^= CrossSection.square((200, 200)).translate((b[2] - 0.85 * dia, 0))
            mouth = mouth.hull()
            wide = mouth.offset(c, quality=96).extrude(0.501).translate((0, 0, low - 0.5))
            cone = Manifold.batch_hull([wide, mouth.extrude(0.001).translate((0, 0, low + c))])
            out[f"{name}, in the face"] = cone ^ open_below.extrude(c + 1).translate((0, 0, low - 0.5))
        return out


def check_halves(c: GridCase) -> list[Check]:
    """What the halves do and do not touch, closed."""
    s, w = c.shadow, c.latch.width / 2
    pads = both(box(w, w + s.pad, s.rim + 0.01, 12, -0.5, s.air))
    hinges = union([box(x - c.hinge.x_end - 1, x + c.hinge.x_end + 1, c.depth - 9, c.depth + 1, -9, 9) for x in c.hinge_xs])
    back = box(-c.length, c.length, c.axis_y - s.behind - s.ledge + s.rim, c.depth + 1, -0.5, s.air)
    pressed = c.lid.translate((0, 0, -0.01)) ^ c.bottom
    contact, behind_it = (pressed ^ pads).volume() / 0.01, ((pressed ^ back) - hinges).volume() / 0.01
    rest = c.lid - pads - back - hinges - box(-w, w, -1, 9, -9, 9)
    whole = (c.length - 2 * len(c.hinge_xs) * (c.hinge.x_end + 1)) * s.behind
    out = [Check("the halves touch at the pads", contact > 60, f"{contact:.0f} mm2"),
           Check("and all along the rear bevel", behind_it > 0.97 * whole, f"{behind_it:.0f} of {whole:.0f} mm2")]
    gap = rest.min_gap(c.bottom, 2.0)
    out.append(Check("and nowhere else but at the hinges", gap >= s.ledge - s.rim - 0.01, f"{gap:.2f} mm between them"))
    free = all((rest.translate((0, 0, -d)) ^ c.bottom).volume() < 1e-3 for d in (0.2, 0.45))
    out.append(Check("the lid could sink 0.45 mm before the rim lands", free, "nothing else in the way" if free else "something is in the way"))
    return out


def check_air(c: GridCase) -> list[Check]:
    """The layout's own check, and what the shadow line does."""
    bad = problems(c.grid, c.drawn)
    return [Check("the layout keeps its spacing, labels included", not bad, "; ".join(bad) or "no problems"), *check_halves(c), *check_rims(c)]


def check_rims(c: GridCase) -> list[Check]:
    """What the shadow line leaves of the walls around the pockets."""
    s = c.shadow
    behind = box(3.2 - c.length / 2, c.length / 2 - 3.2, c.depth - 18.5, c.depth, -1, s.air - 0.01) ^ c.fitted[1]
    cut = {k: (v ^ behind).volume() for k, v in (*c.lid_voids.items(), *c.lead_ins.items())}
    most = max(cut, key=lambda k: cut[k])
    out = [Check("pockets stay out of the lid's walls at the back and the hinges", cut[most] < 0.01,
                 f"{sum(cut.values()):.1f} mm3 cut away" + (f", most by {most}" if cut[most] >= 0.01 else ""))]
    ledge = min((t.void.min_gap(c.plain[0] - c.fitted[0], 6.0), t.name) for t in c.tools)
    out.append(Check("walls beside the ledge", ledge[0] >= 1.55, f"{ledge[0]:.2f} mm, {ledge[1]}"))
    return out


def barrels(c: GridCase) -> list[Manifold]:
    """Cylinders that are exactly the barrels of the lid, between the cones, for the lid as it is printed."""
    h = c.hinge
    return [c.from_hinge(rod(h.knuckle_r, -h.x_knuckle, h.x_knuckle), x).rotate((180, 0, 0)).translate((0, c.depth, c.latch.lid_height))
            for x in c.hinge_xs]


def write_plate(c: GridCase, path: Path, gap: float = 8.0, middle: float = 128.0) -> None:
    """All parts on one plate, the latch in front, around the middle of a bed of 256 mm. The barrels are parts of the lid that
    are modifiers with 100% infill. A 3MF has no such thing, so that is in the file that OrcaSlicer and Bambu Studio have for it."""
    wrapper = lib3mf.get_wrapper()
    model, here, parts_ = wrapper.CreateModel(), wrapper.GetIdentityTransform(), as_printed(c)
    model.SetUnit(lib3mf.ModelUnit.MilliMeter)

    def add(name: str, m: Manifold) -> Any:
        whole, part = m.to_mesh(), model.AddMeshObject()
        part.SetName(name)
        part.SetGeometry([lib3mf.Position(tuple(p)) for p in whole.vert_properties[:, :3].tolist()],
                         [lib3mf.Triangle(tuple(t)) for t in whole.tri_verts.tolist()])
        return part
    boxes = {name: parts_[name].bounding_box() for name in ("latch", "lid", "bottom")}
    y = middle - (sum(b[4] - b[1] for b in boxes.values()) + gap * (len(boxes) - 1)) / 2
    settings = ""
    for name, b in boxes.items():
        way = (middle - (b[0] + b[3]) / 2, y - b[1], 0.0)
        y += b[4] - b[1] + gap
        item = add(name, parts_[name].translate(way))
        if name == "lid":
            whole = model.AddComponentsObject()
            whole.SetName(name)
            inside = [(item, "normal_part", ""), *((add(f"hinge barrel {i}", m.translate(way)), "modifier_part",
                      '      <metadata key="sparse_infill_density" value="100%"/>\n') for i, m in enumerate(barrels(c), 1))]
            for part, kind, more in inside:
                whole.AddComponent(part, here)
                settings += (f'    <part id="{part.GetModelResourceID()}" subtype="{kind}">\n'
                             f'      <metadata key="name" value="{part.GetName()}"/>\n{more}    </part>\n')
            item = whole
            settings = f'  <object id="{whole.GetModelResourceID()}">\n    <metadata key="name" value="{name}"/>\n{settings}  </object>\n'
        model.AddBuildItem(item, here)
    model.QueryWriter("3mf").WriteToFile(str(path))
    with ZipFile(path) as old:
        files = {n: old.read(n) for n in old.namelist()}
    kinds = "[Content_Types].xml"
    files[kinds] = files[kinds].replace(b"</Types>", b'<Default Extension="config" ContentType="text/xml"/></Types>')
    files["Metadata/model_settings.config"] = f'<?xml version="1.0" encoding="UTF-8"?>\n<config>\n{settings}</config>\n'.encode()
    # Without random numbers and the time, the same case gives the same file.
    files["3D/3dmodel.model"] = re.sub(rb' p:UUID="[^"]*"', b"", files["3D/3dmodel.model"])
    with ZipFile(path, "w") as new:
        for n, data in files.items():
            new.writestr(ZipInfo(n), data, ZIP_DEFLATED, 9)


def check_barrels(c: GridCase) -> list[Check]:
    out = sum((b - as_printed(c)["lid"]).volume() for b in barrels(c))
    return [Check("the barrels in plate.3mf are inside the lid", out < 0.01, f"{out:.3f} mm3 sticks out")]


def draw_top(c: GridCase, path: Path) -> None:
    """The bottom seen from above, like the picture of the layout, but from the finished parts."""
    fig, ax = plt.subplots(figsize=(14, 5.1))

    def add(s: CrossSection, color: str, edge: str = "#22384a", **how: Any) -> None:
        loops = [np.vstack([p, p[:1]]) for p in s.to_polygons()]
        codes = [[MplPath.MOVETO, *[MplPath.LINETO] * (len(p) - 2), MplPath.CLOSEPOLY] for p in loops]
        ax.add_patch(PathPatch(MplPath(np.vstack(loops), np.concatenate(codes)), **{"fc": color, "ec": edge, "lw": 0.9} | how))
    s, w, outline = c.shadow, c.latch.width / 2, c.blocks[0].slice(-9)
    add(outline, "#dfe3e6")
    ledge = c.plain[0].slice(-s.drop + 0.01) - c.fitted[0].slice(-s.drop + 0.01)
    add(ledge, "#9fb0bb", lw=0.6)
    add(c.fitted[0].slice(-0.01) ^ c.blocks[0].slice(-0.01), "#eceff1", lw=0.6)
    add(c.finger_cut.slice(-0.001), "#cfd8dd", lw=0.6)
    add(c.finger_cut.slice(-c.finger_round - 0.01), "#b9c5cc", lw=0.6)
    for t in c.tools:
        add(t.void.slice(-0.01), "#4a7fc1", "#1f4a80")
    pockets = union([t.void for t in c.tools]).slice(-0.01)
    seen = [finger.trim_by_plane((0, 0, 1), c.seats[name].up + c.seats[name].floor) for name, made in c.fingers.items() for _, finger in made]
    add(union(seen).project() ^ pockets, flexure.FINGER, "#a85a10", lw=0.4)
    add(c.labels.slice(-0.1), "#111111", lw=0)
    for x in c.hinge_xs:
        add(box(x - c.hinge.x_end, x + c.hinge.x_end, c.axis_y - c.hinge.radius, c.depth, -1, 1).slice(0), "#f08c3e", "#a85a10")
    add(c.latch_part.project() ^ box(-w, w, -1, 20, -1, 1).slice(0), "#f08c3e", "#a85a10")
    add(c.lid.slice(0.01) ^ both(box(w, w + s.pad, s.rim + 0.01, 20, -1, 1)).slice(0), "none", "#c0392b", lw=1.6, ls="--")
    ax.text(-c.length / 2, c.depth + 1.5, f"{c.length:g} × {c.depth:g} mm outside.  Dark edge: ledge, {s.ledge:g} mm wide.  "
            "Red: where the lid's pads rest.", fontsize=11)
    ax.set(xlim=(-c.length / 2 - 2, c.length / 2 + 2), ylim=(-2, c.depth + 6), aspect="equal")
    ax.axis("off")
    fig.tight_layout()
    fig.savefig(path, dpi=150)
    plt.close(fig)


def draw_labels(c: GridCase, path: Path) -> None:
    pockets = unary_union([t.void for t in c.drawn.things])
    grid_labels.picture(c.marks, c.flat(c.blocks[0], -9), c.face, pockets, path)
    grid_labels.picture(c.lid_marks, c.flat(c.blocks[1], 5), c.lid_top, Polygon(), path.with_name("lid_art.png"), rim="#ecd9cf")


def main() -> None:
    if sys.argv[1:] == ["rounding"]:
        full_case_rounding.study(GridCase())
    elif sys.argv[1:] == ["place"]:
        flexure.write_places(flexure.place(GridCase()), flexure.PLACES)
    elif sys.argv[1:] == ["labels"]:
        case = GridCase()
        case.write_labels(OUT)
        draw_labels(case, OUT / "labels.png")
        if not show([*case.check_labels(), *grid_lid.check(case.lid_art, case.lid_marks, case.lid_top)]):
            raise SystemExit("some checks failed")
    elif sys.argv[1:] == ["draw"]:
        full_case_draw.pictures(GridCase(), [
            ("Middle hinge, latch", 4.5), ("Driver disk, 1/2\"", -14.0),
            ("Ratchet head, chamfered pockets", 56.0), ("Beside the hinges, round edges", 96.0)], OUT)
        draw_top(GridCase(), OUT / "top.png")
        draw_labels(GridCase(), OUT / "labels.png")
        flexure.picture(GridCase(), OUT / "fingers.png")
        flexure.plan(GridCase(), OUT / "fingers_top.png")
    else:
        case = GridCase()
        make(case, OUT)
        case.write_labels(OUT)
        write_plate(case, OUT / "plate.3mf")
        if not show([*check_air(case), *check_barrels(case), *flexure.check(case),
                     *grid_lid.check(case.lid_art, case.lid_marks, case.lid_top)]):
            raise SystemExit("some checks failed")


if __name__ == "__main__":
    main()
