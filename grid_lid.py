"""What a UV laser engraves on top of the lid of the 2 x 6 case: the tools as they lie in it, seen from above, with their labels.

grid_case.py builds, checks and writes it, together with the labels of grid_labels.py:

  uv run --all-groups grid_case.py labels       lid_art*.svg and lid_art.png, and the labels, in seconds

Sockets are filled, with their real openings; the rest is outlined. Every field of Art is a setting. X to the right, Y to the
back, in mm from the front left outside corner of the closed case. GRID_LAYOUT.md explains the choices.
"""
from collections.abc import Sequence
from dataclasses import dataclass, replace
from pathlib import Path
from typing import Any

import numpy as np
from shapely import affinity
from shapely.geometry import Point, Polygon, box
from shapely.ops import unary_union

import grid_labels
import inventory as inv
from grid_labels import Labels, Lens, Mark
from hinge_flats import Check
from hinge_layout import Thing
from layout import CLR

SOCKETS = {f"{name} {kind}": (af, od, kind) for kind, rows in
           (("socket", inv.METRIC_6PT + inv.IMPERIAL_6PT), ("12-point", inv.IMPERIAL_12PT)) for name, af, _, od in rows}


@dataclass(frozen=True)
class Art:
    """Settings in mm."""
    labels: Labels = Labels(outside=0.4)
    line: float = 0.8           # width of the outlines
    light: float = 0.6          # bare plastic between a socket and its label
    seam: float = 1.0           # the same in the ratchet, between shaft and neck: there the two places under the laser meet
    seam_round: float = 1.5     # corners at that seam, which hide that the two are not quite in line
    end_round: float = 2.5      # corners at the end of its handle
    small_round: float = 1.0    # those of the extender and the driver disk
    knob: float = 4.0           # from the edge of the ratchet's head to the ring in it. A guess: the knob is not measured
    edge: float = 1.0           # room to where the lid's edges start to round, at least
    least: float = 0.5          # bare plastic between any two things
    letters: float = 0.2        # the same between the letters of dark words: closer than that they could melt together
    corner_guide: float = 20.0  # how far the guides in the corners go along the edges
    # Only the ratchet is longer than the laser's field. Everything else is engraved whole, from the nearest of these two. In this
    # order: the second is lined up with what the first has engraved.
    lenses: tuple[Lens, ...] = (Lens("left", 80, 41.75), Lens("right", 171.5, 41.75))


# ---------------------------------------------------------------- shapes
def rounded(x0: float, y0: float, x1: float, y1: float, r: float) -> Any:
    return box(x0 + r, y0 + r, x1 - r, y1 - r).buffer(r, 24)


def outline(a: Art, shape: Any) -> Any:
    return shape.difference(shape.buffer(-a.line))


def hexagon(x: float, y: float, across_flats: float, turn: float = 0) -> Any:
    angle, r = np.radians(60 * np.arange(6) + turn), across_flats / np.sqrt(3)
    return Polygon(np.c_[x + r * np.cos(angle), y + r * np.sin(angle)])


def tool(a: Art, t: Thing) -> dict[str, Any]:
    """What it looks like from above. The ratchet comes in two parts."""
    assert t.void is not None
    x0, y0, x1, y1 = t.void.buffer(-CLR / 2).bounds
    x, y = (x0 + x1) / 2, (y0 + y1) / 2
    if t.name in SOCKETS:
        af, od, kind = SOCKETS[t.name]
        opening = hexagon(x, y, af)
        if kind == "12-point":
            opening = opening.union(hexagon(x, y, af, 30))
        return {t.name: Point(x, y).buffer(od / 2, 64).difference(opening)}
    if t.name == "ratchet":
        r, half, s = inv.RATCHET["head_dia"] / 2, inv.RATCHET["shaft_dia"] / 2, a.seam_round
        neck, head = x1 - inv.RATCHET["neck_end"], Point(x1 - r, y).buffer(r, 96)
        shaft = rounded(x0, y - half, neck - 20, y + half, a.end_round).union(rounded(neck - 40, y - half, neck, y + half, s))
        body = head.union(box(neck + a.seam, y - half, neck + a.seam + 0.01, y + half)).convex_hull.buffer(-s, 32).buffer(s, 32)
        return {"ratchet's shaft": outline(a, shaft), "ratchet's head": outline(a, body).union(outline(a, head.buffer(-a.knob)))}
    if t.name == "extender":
        e = inv.EXTENSION
        step, thick, thin = x1 - e["female_len"], e["female_od"] / 2, e["shaft_dia"] / 2
        shaft = rounded(x1 - e["length"], y - thin, step + 5, y + thin, a.small_round)
        return {t.name: outline(a, shaft.union(rounded(step, y - thick, x1, y + thick, a.small_round)))}
    if t.name == "adapter":
        body, af = Point(x, y).buffer(inv.REDUCER["body_dia"] / 2, 64), inv.INCH * 3 / 8
        hole = affinity.rotate(box(x - af / 2, y - af / 2, x + af / 2, y + af / 2), 45)
        return {t.name: outline(a, body.difference(hole))}
    assert t.name == "driver disk", t.name
    return {t.name: outline(a, rounded(x0, y0, x1, y1, a.small_round))}


def spaced(a: Art, word: Any) -> Any:
    """Letters that are too close are moved apart, the rest of the word along with them."""
    signs: list[Any] = []
    for part in sorted(word.geoms, key=lambda p: p.bounds[0]):
        if signs and part.bounds[0] < signs[-1].bounds[2] and part.distance(signs[-1]) > a.letters:      # the dot of an i
            signs[-1] = signs[-1].union(part)
        else:
            signs.append(part)
    out, moved = signs[:1], 0.0
    for sign in signs[1:]:
        while affinity.translate(sign, moved).distance(out[-1]) < a.letters:
            moved += 0.01
        out.append(affinity.translate(sign, moved))
    return affinity.translate(unary_union(out), -moved / 2)


def label(a: Art, t: Thing) -> tuple[Any, Any]:
    """What is dark, and the letters left out of it. Sockets have a flag as on the bottom, but with light in between, and
    without a pictogram: their openings show what they are. At what is outlined it is plain text."""
    if t.label is None:
        return Polygon(), Polygon()
    if t.name not in SOCKETS:
        return spaced(a, grid_labels.mark(a.labels, t).letters), Polygon()
    assert t.void is not None
    m = grid_labels.mark(a.labels, replace(t, name=t.name.replace("12-point", "socket"), void=t.void.buffer(a.light - CLR / 2, 64)))
    return m.dark, m.letters


def draw(a: Art, things: Sequence[Thing], top: Any) -> list[Mark]:
    """In the middle of the lid's flat top. A label is one with its tool, so that both are engraved from the same place."""
    out = []
    for t in things:
        dark, letters = label(a, t)
        for name, shape in tool(a, t).items():
            out.append(Mark(name, name, shape.union(dark), shape.union(dark), letters, Polygon()))
    b, to = unary_union([m.dark for m in out]).bounds, top.bounds
    by = (to[0] + to[2] - b[0] - b[2]) / 2, (to[1] + to[3] - b[1] - b[3]) / 2
    return [m._replace(**{k: affinity.translate(getattr(m, k), *by) for k in ("dark", "burn", "letters")}) for m in out]


# ---------------------------------------------------------------- the laser
def places(a: Art, ms: Sequence[Mark]) -> dict[Lens, list[Mark]]:
    """Each thing at the nearest place that has all of it in the field."""
    out = {lens: list[Mark]() for lens in a.lenses}
    for m in ms:
        whole = [lens for lens in a.lenses if grid_labels.field(a.labels, lens).covers(m.burn)]
        if whole:
            out[min(whole, key=lambda lens: abs(m.burn.centroid.x - lens.x))].append(m)
    return out


def guides(a: Art, lens: Lens, ms: Sequence[Mark], top: Any) -> Any:
    """The first place goes by all of the edge of the lid's flat top that is in the field. The second goes by its corners, and by
    the inside of the ratchet's handle, engraved by then: that is where the two have to fit."""
    out = grid_labels.inside(a.labels, top)
    if lens != a.lenses[0]:
        (x0, y0, x1, y1), c = top.bounds, a.corner_guide
        handle, = [m.dark for m in ms if m.name == "ratchet's shaft"]
        out = out.intersection(unary_union([Point(x, y).buffer(c, cap_style="square") for x in (x0, x1) for y in (y0, y1)]))
        out = out.union(grid_labels.inside(a.labels, Polygon(handle.interiors[0])))
    return out.intersection(grid_labels.field(a.labels, lens))


def check(a: Art, ms: Sequence[Mark], top: Any) -> list[Check]:
    """top: the flat part of the lid's top."""
    def small(p: Any) -> bool:
        return bool(max(p.bounds[2] - p.bounds[0], p.bounds[3] - p.bounds[1]) < 1.5 * a.labels.high)
    parts = [(m.name, p) for m in ms for p in getattr(m.dark.union(m.letters), "geoms", [m.dark.union(m.letters)])]     # flags without holes
    everything = unary_union([p for _, p in parts])
    edge = float(everything.distance(top.boundary)) if top.contains(everything) else 0.0
    gaps = [(float(p.distance(q)), n, k, n == k and small(p) and small(q)) for i, (n, p) in enumerate(parts) for k, q in parts[i + 1:]]
    gap, one, other, _ = min(g for g in gaps if not g[3])
    close, word, *_ = min(g for g in gaps if g[3])
    found = {lens.name: len(some) for lens, some in places(a, ms).items()}
    return [Check("the lid's picture stays on its flat top", edge >= a.edge, f"{edge:.2f} mm to where the edges start to round"),
            Check("bare plastic between things on the lid", gap >= a.least, f"{gap:.2f} mm, {one} to {other if other != one else 'its label'}"),
            Check("and between the letters of its dark words", close > a.letters - 0.001, f"{close:.2f} mm, {word}"),
            Check("everything on the lid is whole in one place under the laser", sum(found.values()) == len(ms),
                  ", ".join(f"{n} {name}" for name, n in found.items()) + f", of {len(ms)}")]


# ---------------------------------------------------------------- output
def write(a: Art, ms: Sequence[Mark], case: Any, top: Any, folder: Path) -> None:
    """As grid_labels.write, but with other guides."""
    grid_labels.page(folder / "lid_art.svg", ms, grid_labels.inside(a.labels, top), case, case.bounds, frame=False)
    h = a.labels.field / 2
    for lens, some in places(a, ms).items():
        grid_labels.page(folder / f"lid_art_{lens.name}.svg", some, guides(a, lens, ms, top), case,
                         (lens.x - h, lens.y - h, lens.x + h, lens.y + h), frame=True)
