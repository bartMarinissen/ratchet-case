"""The case of 2 x 6 gridfinity cells: the layout of grid_layout.py, built as in full_case.py.

  uv run --all-groups grid_case.py              build, check and export to case/grid/, with the labels to engrave as labels.svg
  uv run --all-groups grid_case.py draw         pictures of it: case.png, sections.png, top.png, fingers.png and fingers_top.png
  uv run --all-groups grid_case.py place        turn the spring fingers to where they fit, after a change of the layout
  uv run --all-groups grid_case.py rounding     how far the outside edges can be rounded

Same hinges, a longer latch, a higher bottom and lid, lower sockets, thinner walls, smaller labels, and the
spring fingers of flexure.py in the pockets.
"""
import sys
from dataclasses import dataclass, field, replace
from functools import cached_property
from html import escape
from itertools import combinations
from pathlib import Path
from typing import Any

import matplotlib.pyplot as plt
import numpy as np
from build123d import Rot
from manifold3d import CrossSection, Manifold
from matplotlib.patches import PathPatch
from matplotlib.path import Path as MplPath

import flexure
import full_case_draw
import full_case_rounding
import inventory as inv
import parts
from full_case import Tool, centred, make, solid, union
from grid_layout import GridPlan, Layout, build, problems, ratchet
from hinge_layout import Thing
from hinge_flats import Check, show
from hinge_shapes import both, box
from latch_catch import CatchLatch, LongLatch
from shadow_line import ShadowLine
from layout import CLR, FINGER_DOWN, GRAB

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
    engraved: bool = True           # with a laser; they still have their place in the layout and the checks
    text_proud: float = 0.0
    relief: float = 0.0
    finger_in_lid: bool = False
    lead_in: float = 1.0
    # A steep chamfer around the mouths of the sockets' pockets: how wide, and how deep.
    mouth: float = 0.4
    mouth_deep: float = 0.8
    grab: float = 8.0               # lower than in Case: the pockets in the lid need less room to turn
    disk_up: float = GRAB           # how far the driver disk's void reaches above the parting plane
    text: float = GridPlan.text
    wall: float = GridPlan.wall - 0.05
    lid_wall: float = 1.1           # only at the lid's face, where the pockets are widest
    side_wall: float = GridPlan.wall - 0.05
    label_gap: float = GridPlan.label_gap - 0.05
    finger_chamfer: float = 1.0
    finger_round: float = 2.0       # radius of the finger cutout's front and rear rims
    adapter_up: float = 7.75        # how far the adapter's void reaches above the parting plane; then it stands as high as the sockets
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
        else:
            e = inv.EXTENSION
            void, real = (solid(parts.extension(e, clr=c)) for c in (CLR, 0.0))
            void, real = (m.translate((0, 0, -m.bounding_box()[5] / 2)) for m in (void, real))
            step, shift = x + e["length"] / 2 - e["female_len"], CLR / 4
        void, real = centred(void, x, y), centred(real, x + shift, y)
        up = void.trim_by_plane((0, 0, 1), 0)
        halves = [up] if step is None else [up.trim_by_plane((1, 0, 0), step), up.trim_by_plane((-1, 0, 0), -step)]
        return Tool(t.name, void, real, [p.hull() for p in halves])

    # ------------------------------------------------ the mouths of the pockets
    @cached_property
    def mouths(self) -> dict[str, Manifold]:
        if not self.mouth:
            return {}
        out = {}
        for t in self.tools:
            if self.has_fingers(t.name) and t.name != "adapter":
                hole = t.void.slice(-0.01)
                wide = hole.offset(self.mouth, quality=128).extrude(1)
                out[t.name] = Manifold.batch_hull([wide, hole.extrude(0.001).translate((0, 0, -self.mouth_deep))])
        return out

    @cached_property
    def slotted(self) -> Manifold:
        return super().slotted - union(list(self.mouths.values()))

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


def check_mouths(c: GridCase) -> list[Check]:
    """What the chamfers around the pockets leave of the bottom's face."""
    if not c.mouths:
        return []
    x0, y0, _, x1, y1, _ = c.blocks[0].bounding_box()
    others = {t.name: t.void for t in c.tools if t.name not in c.mouths} | {"finger cutout": c.finger_cut}
    others["edge, hinges and latch"] = box(x0 - 5, x1 + 5, y0 - 5, y1 + 5, -c.mouth_deep, 0) - c.fitted[0]
    wall, where = min([(a.min_gap(b, 6.0), f"{n} / {m}") for (n, a), (m, b) in combinations(c.mouths.items(), 2)]
                      + [(a.min_gap(b, 6.0), f"{n} / {m}") for n, a in c.mouths.items() for m, b in others.items()])
    text, there = min((m.min_gap(c.labels, 6.0), n) for n, m in c.mouths.items())
    return [Check("bottom: from the chamfers to each other and all else", wall >= 0.65, f"{wall:.2f} mm, {where}"),
            Check("bottom: from the chamfers to the labels", text >= 0.05, f"{text:.2f} mm, {there}")]


def write_labels(c: GridCase, path: Path) -> None:
    """The labels as filled outlines in mm, seen from above, on a page as large as the case. The outline of the
    case is there to line them up, in a layer and a colour of its own; it is not to be engraved."""
    def outline(s: CrossSection) -> str:
        return " ".join("M" + " L".join(f"{x + c.length / 2:.3f},{c.depth - y:.3f}" for x, y in p) + " Z" for p in s.to_polygons())
    text = c.labels.slice(-0.1)
    paths = []
    for name, x0, y0, x1, y1 in c.label_boxes:
        one = text ^ CrossSection.square((x1 - x0 + 0.4, y1 - y0 + 0.4)).translate((x0 - 0.2, y0 - 0.2))
        assert one.area() > 0, name
        paths.append(f'    <path d="{outline(one)}"><title>{escape(name)}</title></path>')
    layer = 'inkscape:groupmode="layer" inkscape:label'
    path.write_text("\n".join([
        '<svg xmlns="http://www.w3.org/2000/svg" xmlns:inkscape="http://www.inkscape.org/namespaces/inkscape" '
        f'width="{c.length:g}mm" height="{c.depth:g}mm" viewBox="0 0 {c.length:g} {c.depth:g}">',
        f'  <g id="labels" {layer}="labels" fill="#000000" fill-rule="evenodd" stroke="none">', *paths, "  </g>",
        f'  <g id="outline" {layer}="outline, not to engrave" fill="none" stroke="#ff0000" stroke-width="0.1">',
        f'    <path d="{outline(c.blocks[0].slice(-9))}"/>', "  </g>", "</svg>", ""]))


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
    for m in c.mouths.values():
        add(m.slice(-0.01), "#cfe0f3", lw=0.4)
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


def main() -> None:
    if sys.argv[1:] == ["rounding"]:
        full_case_rounding.study(GridCase())
    elif sys.argv[1:] == ["place"]:
        flexure.write_places(flexure.place(GridCase()), flexure.PLACES)
    elif sys.argv[1:] == ["draw"]:
        full_case_draw.pictures(GridCase(), [
            ("Middle hinge, latch", 4.5), ("Driver disk, 1/2\"", -14.0),
            ("Ratchet head, chamfered pockets", 56.0), ("Beside the hinges, round edges", 96.0)], OUT)
        draw_top(GridCase(), OUT / "top.png")
        flexure.picture(GridCase(), OUT / "fingers.png")
        flexure.plan(GridCase(), OUT / "fingers_top.png")
    else:
        case = GridCase()
        make(case, OUT)
        write_labels(case, OUT / "labels.svg")
        if not show([*check_air(case), *check_mouths(case), *flexure.check(case)]):
            raise SystemExit("some checks failed")


if __name__ == "__main__":
    main()
