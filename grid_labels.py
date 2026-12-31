"""The labels of the 2 x 6 case, for a UV laser: dark flags that start at the pocket they belong to, with the text left out.

grid_case.py builds, checks and writes them:

  uv run --all-groups grid_case.py labels       only the labels: labels*.svg and labels.png, in seconds

Every field of Labels is a setting. They only follow the pockets of grid_layout.py and never move them. X to the right,
Y to the back, in mm from the front left outside corner of the case. GRID_LAYOUT.md explains the choices.
"""
from collections.abc import Sequence
from dataclasses import dataclass
from functools import lru_cache
from html import escape
from pathlib import Path
from typing import Any, NamedTuple

import matplotlib.pyplot as plt
import numpy as np
import shapely
from matplotlib.font_manager import FontProperties
from matplotlib.patches import PathPatch
from matplotlib.path import Path as MplPath
from matplotlib.textpath import TextPath
from shapely import affinity
from shapely.geometry import Point, Polygon, box
from shapely.geometry.polygon import orient
from shapely.ops import unary_union

from hinge_flats import Check
from hinge_layout import Thing

FONTS = Path(__file__).parent / "fonts"


class Lens(NamedTuple):
    """A place of the case under the laser: where the middle of the lens is."""
    name: str
    x: float
    y: float


@dataclass(frozen=True)
class Labels:
    """Settings in mm."""
    font: str = "AtkinsonHyperlegible-Bold.ttf"     # in fonts/
    high: float = 2.3           # of the digits
    unit: float = 0.7           # mm, compared to the digits
    unit_gap: float = 0.35      # before it
    inside: float = 0.4         # from the pocket to the text
    outside: float = 0.45       # from the text to the flag's edge
    side: float = 0.75          # the same at the text's ends
    corner: float = 0.8         # radius
    icon: float = 4.0           # size of the pictogram of a 12-point socket
    icon_gap: float = 0.55      # from it to the flag
    overrun: float = 0.3        # flags go this far over the pocket's edge, so that none falls short of it
    least: float = 0.5          # room around flags, to anything but their own pocket
    guide: float = 1.0          # width of the guides, to line things up with
    guide_gap: float = 0.3      # bare plastic between a guide and the edge it follows, when all is in line
    # The laser. Its beam leans away from the middle of the lens, so what goes over an edge falls to the pocket's floor if the
    # flag is on the side of the pocket that faces the lens. In each place a corner of the case is in the field, to line it up.
    field: float = 170.0
    margin: float = 3.0         # labels stay this far inside it
    focal: float = 254.0        # usual for such a field; only says how much the beam leans
    wall_dose: float = 0.1      # of what the face gets, at most this much on a pocket's wall
    lenses: tuple[Lens, ...] = (Lens("front_left", 77.5, -5), Lens("right", 205, -5), Lens("back_left", 84, 60))


class Mark(NamedTuple):
    name: str
    text: str
    dark: Any       # polygons, up to the pocket's edge
    burn: Any       # the same, but over that edge
    letters: Any    # what is left out of it: the text, and the opening of the pictogram
    pocket: Any


# ---------------------------------------------------------------- shapes
@lru_cache(None)
def glyphs(text: str, font: str) -> Any:
    """In units of the digits' height, on y = 0."""
    def outline(t: str) -> Any:
        out = Polygon()
        for loop in TextPath((0, 0), t, size=200, prop=FontProperties(fname=str(FONTS / font))).to_polygons():
            points = np.asarray(loop)
            out = out.symmetric_difference(Polygon(points).buffer(0)) if len(points) > 3 else out
        return out
    k = 1 / outline("1").bounds[3]
    return affinity.scale(outline(text), k, k, origin=(0, 0))


def written(l: Labels, text: str) -> Any:
    """Around x = 0, on y = 0. The unit mm is smaller."""
    size, mm = (text[:-2], text[-2:]) if text.endswith("mm") else (text, "")
    out = affinity.scale(glyphs(size, l.font), l.high, l.high, origin=(0, 0))
    if mm:
        unit = affinity.scale(glyphs(mm, l.font), l.unit * l.high, l.unit * l.high, origin=(0, 0))
        out = out.union(affinity.translate(unit, out.bounds[2] + l.unit_gap - unit.bounds[0]))
    return affinity.translate(out, -(out.bounds[0] + out.bounds[2]) / 2)


def centred(l: Labels, text: str) -> tuple[Any, float]:
    """In the middle of its flag's height, and that height without the edges. Words look too low or too high in the middle of
    what they take, as most of their ink is in the small letters. So they go halfway to where that is in the middle."""
    out = written(l, text)
    if text[0].isdigit():
        return affinity.translate(out, 0, -l.high / 2), l.high
    low, high = out.bounds[1], out.bounds[3]
    return affinity.translate(out, 0, -((low + high) / 2 + out.centroid.y) / 2), high - low


def rounded(l: Labels, x0: float, y0: float, x1: float, y1: float) -> Any:
    return box(x0 + l.corner, y0 + l.corner, x1 - l.corner, y1 - l.corner).buffer(l.corner, 16)


def icon(l: Labels, x: float, y: float) -> tuple[Any, Any]:
    """A 12-point socket, seen from its end: its wall and its opening."""
    a, r = np.radians(15 * np.arange(24) + 15), l.icon / 2 * np.where(np.arange(24) % 2, 0.60, 0.78)
    opening = Polygon(np.c_[x + r * np.cos(a), y + r * np.sin(a)])
    return Point(x, y).buffer(l.icon / 2, 48).difference(opening), opening


def mark(l: Labels, t: Thing) -> Mark:
    assert t.void is not None and t.label is not None
    text, tall = centred(l, t.text)
    x0, y0, x1, y1 = t.void.bounds
    x, y, half, deep = (x0 + x1) / 2, (y0 + y1) / 2, text.bounds[2] + l.side, l.inside + tall + l.outside
    more, opening = Polygon(), Polygon()
    if t.name == "extender":        # behind it, on its own
        x, y = t.label.centroid.x, t.label.centroid.y
        flag, at = rounded(l, x - half, y - tall / 2 - l.outside, x + half, y + tall / 2 + l.outside), (x, y)
    elif t.name == "driver disk":   # behind it
        flag, at = rounded(l, x - half, y, x + half, y1 + deep), (x, y1 + l.inside + tall / 2)
    elif t.name == "adapter":       # right of it
        flag, at = rounded(l, x, y - tall / 2 - l.outside, x1 + 2 * half, y + tall / 2 + l.outside), (x1 + half, y)
    elif t.turned:                  # the same, upright
        text = affinity.rotate(text, 90, origin=(0, 0))
        flag, at = rounded(l, x, y - half, x1 + deep, y + half), (x1 + l.inside + tall / 2, y)
    else:                           # in front of it
        flag, at = rounded(l, x - half, y0 - deep, x + half, y), (x, y0 - l.inside - tall / 2)
        if t.name.endswith("12-point"):
            more, opening = icon(l, x - half - l.icon_gap - l.icon / 2, y0 - deep + l.icon / 2)
    text = affinity.translate(text, *at)
    flag = flag.difference(text)
    return Mark(t.name, t.text, flag.difference(t.void).union(more), flag.difference(t.void.buffer(-l.overrun)).union(more),
                text.union(opening), t.void)


def marks(l: Labels, things: Sequence[Thing]) -> list[Mark]:
    return [mark(l, t) for t in things if t.label is not None]


# ---------------------------------------------------------------- the laser
def on_wall(l: Labels, m: Mark, lens: Lens) -> float:
    """How much of what the face gets lands on the pocket's wall below the flag, at most. Infinite if it is out of the field."""
    if not field(l, lens).covers(m.burn):
        return float("inf")
    edge = np.array(shapely.segmentize(orient(m.pocket), 0.3).exterior.coords)
    at, along = (edge[1:] + edge[:-1]) / 2, np.diff(edge, axis=0)
    out = np.c_[along[:, 1], -along[:, 0]] / np.hypot(*along.T)[:, None]     # from the pocket into its wall
    under = shapely.intersects_xy(m.dark.buffer(0.02), at)
    lean = (at - np.array(lens[1:])) / l.focal
    return max(0.0, float((lean * out).sum(1)[under].max())) if under.any() else 0.0


def places(l: Labels, ms: Sequence[Mark]) -> dict[Lens, list[Mark]]:
    """Each label where the least of it lands on a wall."""
    out: dict[Lens, list[Mark]] = {lens: [] for lens in l.lenses}
    for m in ms:
        out[min(l.lenses, key=lambda lens: on_wall(l, m, lens))].append(m)
    return out


def field(l: Labels, lens: Lens) -> Any:
    h = l.field / 2 - l.margin
    return box(lens.x - h, lens.y - h, lens.x + h, lens.y + h)


def inside(l: Labels, shape: Any) -> Any:
    """A guide along its edge."""
    return shape.buffer(-l.guide_gap, 48).difference(shape.buffer(-l.guide_gap - l.guide, 48))


def ring(l: Labels, m: Mark) -> Any:
    """A guide around its pocket, on the face: the floor of the pocket is too deep to see it in the right place."""
    return m.pocket.buffer(l.guide_gap + l.guide, 48).difference(m.pocket.buffer(l.guide_gap, 48))


def guides(l: Labels, some: Sequence[Mark], holed: Any) -> Any:
    """Around the pockets of these labels, as far as that fits. holed: the bottom's face as it is, with all holes. Rings that
    touch are one shape, as software may leave out what two shapes have in common."""
    return unary_union([ring(l, m) for m in some]).intersection(holed.buffer(-l.guide_gap, 48)).buffer(-0.1).buffer(0.1)


def check(l: Labels, ms: Sequence[Mark], face: Any, hinges: Any, holed: Any) -> list[Check]:
    """face: the bottom's face without its cutouts, but with the pockets still filled. holed: with all holes."""
    away = box(*face.bounds).buffer(9).difference(face).union(hinges)
    room = [(float(m.dark.distance(away)), f"{m.name} to the edge or a cutout") for m in ms]
    room += [(float(m.dark.distance(o.pocket)), f"{m.name} to {o.name}") for m in ms for o in ms if o is not m]
    room += [(float(m.dark.distance(o.dark)), f"{m.name} to the label of {o.name}") for i, m in enumerate(ms) for o in ms[i + 1:]]
    dose = [(on_wall(l, m, lens), m.name) for lens, some in places(l, ms).items() for m in some]
    (gap, where), (most, name) = min(room), max(dose)
    around = {lens.name: [(float(guides(l, [m], holed).intersection(field(l, lens)).area / ring(l, m).area), m.name) for m in some]
              for lens, some in places(l, ms).items()}
    (part, short), whole = min(p for some in around.values() for p in some), {n: sum(p > 0.95 for p, _ in some) for n, some in around.items()}
    return [Check("room around the labels", gap >= l.least, f"{gap:.2f} mm, {where}"),
            Check("engraving beside the edges misses the pockets' walls", most <= l.wall_dose,
                  f"{100 * most:.0f}% of the dose at most, {name}; none at {sum(d < 0.005 for d, _ in dose)} of {len(dose)} labels"),
            Check("guides around the pockets, at least five whole ones per place", min(whole.values()) >= 5 and part > 0.25,
                  ", ".join(f"{k} of {len(around[n])} {n}" for n, k in whole.items()) + f"; the least is {100 * part:.0f}%, {short}")]


# ---------------------------------------------------------------- output
def loops(shape: Any) -> list[np.ndarray]:
    """Counterclockwise, and holes clockwise."""
    polygons = [orient(p) for p in getattr(shape, "geoms", [shape]) if isinstance(p, Polygon) and not p.is_empty]
    return [np.array(r.coords)[:-1] for p in polygons for r in (p.exterior, *p.interiors)]


def write(l: Labels, ms: Sequence[Mark], case: Any, holed: Any, folder: Path) -> None:
    """Filled outlines in mm, seen from above. labels.svg has all of them on a page as large as the case. The others are one per
    place of the lens: a page as large as its field, with the lens over the middle.

    Four layers, each with its own colour. Black: the flags. Blue: the letters in them, which can be left out, or whitened with
    other settings. The other two are not to be engraved. Red: the guides, to line things up. Green: thin lines for the field of
    the laser and the outside of the case."""
    x0, y0, x1, y1 = case.bounds
    page(folder / "labels.svg", ms, guides(l, ms, holed), case, (x0, y0, x1, y1), frame=False)
    for lens, some in places(l, ms).items():
        h = l.field / 2
        page(folder / f"labels_{lens.name}.svg", some, guides(l, some, holed).intersection(field(l, lens)), case,
             (lens.x - h, lens.y - h, lens.x + h, lens.y + h), frame=True)


def page(path: Path, some: Sequence[Mark], guide: Any, case: Any, view: tuple[float, float, float, float], frame: bool) -> None:
    x0, y0, x1, y1 = view
    w, h, layer = f"{x1 - x0:g}", f"{y1 - y0:g}", 'inkscape:groupmode="layer" inkscape:label'

    def d(points: np.ndarray, close: str = " Z") -> str:
        return "M" + " L".join(f"{x - x0:.3f},{y1 - y:.3f}" for x, y in points) + close

    def seen(shape: Any) -> str:
        """Its outline, as far as it is on the page."""
        lines = shapely.line_merge(shape.boundary.intersection(box(*view)))
        return " ".join(d(np.array(g.coords), "") for g in getattr(lines, "geoms", [lines]) if g.geom_type in ("LineString", "LinearRing") and not g.is_empty)

    def filled(name: str, color: str, shapes: Sequence[tuple[str, Any]]) -> list[str]:
        paths = [f'    <path d="{" ".join(d(p) for p in loops(s))}"><title>{escape(text)}</title></path>' for text, s in shapes]
        note = f"{name}, not to engrave" if name == "guides" else name
        return [f'  <g id="{name}" {layer}="{note}" fill="{color}" fill-rule="evenodd" stroke="none">', *paths, "  </g>"]
    thin = [f'    <rect width="{w}" height="{h}"/>'] if frame else []
    thin += [f'    <path d="{line}"/>' for line in (seen(case),) if line]
    path.write_text("\n".join([
        '<svg xmlns="http://www.w3.org/2000/svg" xmlns:inkscape="http://www.inkscape.org/namespaces/inkscape" '
        f'width="{w}mm" height="{h}mm" viewBox="0 0 {w} {h}">',
        *filled("labels", "#000000", [(m.text, m.burn) for m in some]), *filled("letters", "#0000ff", [(m.text, m.letters) for m in some]),
        *filled("guides", "#ff0000", [("guide", g) for g in getattr(guide, "geoms", [guide])]),
        f'  <g id="outline" {layer}="field and outside, not to engrave" fill="none" stroke="#00a000" stroke-width="0.1">', *thin, "  </g>", "</svg>", ""]))


def picture(ms: Sequence[Mark], case: Any, face: Any, pockets: Any, path: Path, rim: str = "#ffffff") -> None:
    """Only the face, as it will look, in beige."""
    fig, ax = plt.subplots(figsize=(16, 5.5))

    def add(shape: Any, color: str, **how: Any) -> None:
        ps = loops(shape)
        if not ps:
            return
        codes = [[MplPath.MOVETO, *[MplPath.LINETO] * (len(p) - 1), MplPath.CLOSEPOLY] for p in ps]
        ax.add_patch(PathPatch(MplPath(np.vstack([np.vstack([p, p[:1]]) for p in ps]), np.concatenate(codes)), **{"fc": color, "ec": "none"} | how))
    add(case, rim, ec="#b5b5b5", lw=0.8)
    add(face, "#f7e6de", ec="#999999", lw=0.6)
    add(pockets, "#a9b4bf")
    add(unary_union([m.dark for m in ms]), "#3a302b")
    x0, y0, x1, y1 = case.bounds
    ax.set(xlim=(x0 - 1, x1 + 1), ylim=(y0 - 1, y1 + 1), aspect="equal")
    ax.axis("off")
    fig.tight_layout(pad=0.2)
    fig.savefig(path, dpi=150)
    plt.close(fig)
