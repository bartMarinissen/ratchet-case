"""The whole case: two halves with three flush hinges, the latch, and the tools' voids.

  uv run --all-groups full_case.py            build, check and export to case/full/

Puts together what the other scripts define: positions from hinge_layout.py, voids from
parts.py, the hinge of hinge_flats.py and the latch of latch_catch.py.

Frame: X to the right from the middle of the case, Y to the back from its front, Z up from
the parting plane. The lid is modelled closed, in place.

The tools stick up to 10 mm out of the bottom, so while the lid turns they would hit the
front of their pockets in it. Those pockets are therefore swept along the lid's way: they
get up to 2.5 mm wider at the parting plane, most for what lies close to the hinges.
"""
from collections.abc import Sequence
from concurrent.futures import ThreadPoolExecutor
from dataclasses import dataclass, field
from functools import cached_property
from pathlib import Path

import numpy as np
from build123d import Part, Pos, Rot
from manifold3d import CrossSection, Manifold, Mesh, OpType
from scipy.sparse import coo_array
from scipy.sparse.csgraph import connected_components
from scipy.spatial import cKDTree

import inventory as inv
import parts
from hinge_flats import Check, Hinge, overhang, show
from hinge_layout import Plan, Thing, build
from hinge_shapes import both, box, go, mesh, rod, turn
from latch_catch import CatchLatch
from layout import (
    CLR, FINGER_CHAMFER, FINGER_DOWN, FINGER_UP, GRAB, LABEL_GAP, PART_Z, SHAFT_EXTRA, TEXT,
    TEXT_DEPTH, TEXT_PROUD, WALL,
)

OUT = Path(__file__).parent / "case" / "full"


def union(ms: Sequence[Manifold]) -> Manifold:
    return Manifold.batch_boolean(list(ms), OpType.Add)


def solid(part: Part, tolerance: float = 0.01, angle: float = 0.1) -> Manifold:
    """A build123d part as a mesh."""
    out = []
    for s in part.solids():
        points, faces = s.tessellate(tolerance, angle)
        # Every face has its own points along the edges: make them one.
        at = np.array([tuple(p) for p in points])
        pairs = cKDTree(at).query_pairs(1e-4, output_type="ndarray")
        links = coo_array((np.ones(len(pairs)), (pairs[:, 0], pairs[:, 1])), shape=(len(at), len(at)))
        _, same = connected_components(links, directed=False)
        first = np.unique(same, return_index=True)[1]
        tri = same[np.array(faces)]
        tri = tri[(tri != np.roll(tri, 1, axis=1)).all(axis=1)]
        one = Manifold(Mesh(at[first].astype(np.float32), tri.astype(np.uint32)))
        assert one.volume() > 0, one.status()
        out.append(one)
    return union(out)


def centred(m: Manifold, x: float, y: float) -> Manifold:
    """Moved in plan so that its bounding box is centred there."""
    b = m.bounding_box()
    return m.translate((x - (b[0] + b[3]) / 2, y - (b[1] + b[4]) / 2, 0))


@dataclass(frozen=True)
class Tool:
    """A tool's void, and the tool itself, without clearance, to check with."""
    name: str
    void: Manifold
    real: Manifold
    pieces: list[Manifold]      # convex, together the part of the void above the parting plane


@dataclass(frozen=True)
class Case:
    """Settings in mm."""
    # Radii of the outside edges, as large as full_case_rounding.py finds possible.
    corner: float = 8.0         # upright edges; more would cut into the hinges
    round_bottom: float = 5.0   # around the underside; more would cut into the latch's teeth
    round_lid: float = 2.9      # around the top; more would make the walls beside the pockets thinnest
    # The same across the corners, seen along the diagonal: larger, so they are soft like a pillow's.
    pillow_bottom: float = 13.0 # up to 23 fits, but looks like a boat's hull
    pillow_lid: float = 7.5     # more would thin the wall at the 5/32 socket's pocket
    bed_overhang: float = 60    # both of these start on the bed at this overhang, not level with it
    engraved: bool = False      # the labels come later, on the finished bottom: no room for them in it
    text_proud: float = TEXT_PROUD  # how far the labels stick out of the bottom
    relief: float = 0.3         # depth of the lid's relief over them, 0 for none
    relief_margin: float = 0.4  # around them
    finger_in_lid: bool = True  # the finger cutout goes on into the lid
    lead_in: float = 1.5        # chamfer around the lid's pockets, for tools that stand a bit off
    grab: float = GRAB          # how far the sockets' voids reach above the parting plane
    plugs: bool = False         # hexagonal, on the floors of the sockets' pockets: sockets now go in hex side up
    text: float = TEXT          # font size of the labels
    # What check() asks for at least.
    wall: float = WALL - 0.05   # between voids in the bottom
    lid_wall: float = 1.2       # and in the lid
    side_wall: float = 1.8      # from voids to the outside, hinges and latch
    label_gap: float = LABEL_GAP - 0.1
    plan: Plan = Plan()
    hinge: Hinge = Hinge()
    latch: CatchLatch = field(default_factory=CatchLatch)

    # ------------------------------------------------ places
    @cached_property
    def planned(self) -> tuple[list[Thing], list[Thing], tuple[float, float, float, float], float, float]:
        things, hardware, cut, length, depth, _ = build(self.plan)
        return things, hardware, cut.bounds, length, depth

    @property
    def length(self) -> float:
        return self.planned[3]

    @property
    def depth(self) -> float:
        return self.planned[4]

    @property
    def axis_y(self) -> float:
        return self.depth - self.hinge.radius

    @property
    def hinge_xs(self) -> list[float]:
        bs = [t.bounds for t in self.planned[1] if t.name == "hinge"]
        return [(b[0] + b[2]) / 2 - self.length / 2 for b in bs]

    def to_hinge(self, m: Manifold, x: float = 0) -> Manifold:
        return m.translate((-x, -self.axis_y, 0))

    def from_hinge(self, m: Manifold, x: float = 0) -> Manifold:
        return m.translate((x, self.axis_y, 0))

    def to_latch(self, m: Manifold) -> Manifold:
        return m.translate((0, -self.latch.snap.radius, -self.latch.axis_height))

    def from_latch(self, m: Manifold) -> Manifold:
        return m.translate((0, self.latch.snap.radius, self.latch.axis_height))

    @cached_property
    def latch_deep(self) -> float:
        """How far back the latch's recess in the lid reaches."""
        above = CrossSection.square((60, 60)).translate((-30, -self.latch.axis_height))
        return self.latch.snap.radius + float((self.latch.pocket ^ above).bounds()[2])

    def opened(self, m: Manifold, deg: float) -> Manifold:
        """The lid, or what is on it, opened by deg."""
        return self.from_hinge(turn(self.to_hinge(m), deg))

    # ------------------------------------------------ tools
    @cached_property
    def finger_cut(self) -> Manifold:
        x0, y0, x1, y1 = self.planned[2]
        c, half = FINGER_CHAMFER, self.length / 2
        size = np.array([[x0 - half, y0, -FINGER_DOWN], [x1 - half, y1, FINGER_UP]])

        def within(dx: float, dy: float, dz: float) -> Manifold:
            (a, b, d), (e, f, g) = size + np.outer([1, -1], [dx, dy, dz])
            return box(a, e, b, f, d, g)
        return Manifold.batch_hull([within(0, c, c), within(c, 0, c), within(c, c, 0)])

    def tool(self, t: Thing) -> Tool:
        assert t.void is not None
        b = t.void.bounds
        x, y = (b[0] + b[2]) / 2 - self.length / 2, (b[1] + b[3]) / 2
        cuts: list[float] = []      # in x: between them the upper part is convex
        level = 0.0                 # height of a step in it
        if t.name.endswith(("socket", "12-point")):
            points = 12 if t.name.endswith("12-point") else 6
            rows = inv.IMPERIAL_12PT if points == 12 else [*inv.METRIC_6PT, *inv.IMPERIAL_6PT]
            _, nominal, high, od = next(s for s in rows if s[0] == t.name.split()[0])
            low = max(-PART_Z, self.grab - high - CLR)
            void, real = (solid(parts.socket(od, nominal, points, high, clr=c, plug=plug)).translate((0, 0, low))
                          for c, plug in ((CLR, self.plugs), (0.0, True)))     # the socket itself always has its hole
        elif t.name == "ratchet":
            r = inv.RATCHET
            x0, _, x1, _ = self.planned[2]
            wide = (x0 + x1) / 2 - self.length / 2
            def ratchet(clr: float, extra: float) -> Manifold:
                part = parts.ratchet(r, clr=clr, wide_from=wide - x, wide_extra=extra)
                return solid(Pos(0, 0, -parts.ratchet_axis_z(r, clr=clr)) * part)
            void, real = ratchet(CLR, SHAFT_EXTRA), ratchet(0.0, 0.0)
            head = x + r["length"] / 2 - r["head_dia"] / 2
            cuts, level = [wide, x1 - self.length / 2, head - 0.35 * r["head_dia"]], (r["shaft_dia"] + CLR) / 2 + 0.3
        elif t.name == "driver disk":
            void, real = (solid(parts.disc(inv.DISC, clr=c)) for c in (CLR, 0.0))
            void, real = (m.translate((0, 0, -m.bounding_box()[5] / 2)) for m in (void, real))
        elif t.name == "extender":
            e = inv.EXTENSION
            void, real = (solid(Rot(0, 0, 180) * parts.extension(e, clr=c)) for c in (CLR, 0.0))
            void, real = (m.translate((0, 0, -m.bounding_box()[5] / 2)) for m in (void, real))
            cuts = [x - e["length"] / 2 + e["female_len"]]
        else:
            assert t.name == "adapter", t.name
            void, real = (solid(parts.reducer(inv.REDUCER, clr=c)) for c in (CLR, 0.0))
            void, real = (m.translate((0, 0, -m.bounding_box()[5] / 2)) for m in (void, real))
            cuts = [x + inv.REDUCER["length"] / 2 - inv.REDUCER["body_len"]]
        # At their shoulders there is CLR / 2 in all, not on each side; they lie in the middle of that.
        shift = {"extender": -CLR / 4, "adapter": CLR / 4}.get(t.name, 0.0)
        void, real = centred(void, x, y), centred(real, x + shift, y)
        up = void.trim_by_plane((0, 0, 1), 0)
        ends = [-999.0, *cuts, 999.0]
        layers = [up.trim_by_plane((0, 0, -1), -level), up.trim_by_plane((0, 0, 1), level)] if level else [up]
        pieces = [p.trim_by_plane((1, 0, 0), a).trim_by_plane((-1, 0, 0), -b)
                  for p in layers for a, b in zip(ends, ends[1:])]
        return Tool(t.name, void, real, [p.hull() for p in pieces if p.volume() > 1e-6])

    @cached_property
    def tools(self) -> list[Tool]:
        return [self.tool(t) for t in self.planned[0]]

    def swept(self, t: Tool, step: float = 1.5) -> Manifold:
        """All the room the tool's void takes in the lid while the lid opens and closes."""
        out = []
        for p in t.pieces:
            last, deg = p, 0.0
            while last.bounding_box()[5] > 0:
                deg += step
                ahead = self.opened(p, -deg)
                out.append(Manifold.batch_hull([last, ahead]))
                last = ahead
        return union(out)

    # ------------------------------------------------ labels
    @cached_property
    def label_boxes(self) -> list[tuple[str, float, float, float, float]]:
        half = self.length / 2
        return [(t.text, t.label.bounds[0] - half, t.label.bounds[1], t.label.bounds[2] - half, t.label.bounds[3])
                for t in self.planned[0] if t.label is not None]

    @cached_property
    def labels(self) -> Manifold:
        out = []
        for text, x0, y0, x1, y1 in self.label_boxes:
            m = solid(parts.label(text, size=self.text, depth=TEXT_DEPTH), 0.02, 0.4)
            m = m.rotate((0, 0, 90)) if y1 - y0 > x1 - x0 else m
            out.append(centred(m, (x0 + x1) / 2, (y0 + y1) / 2).translate((0, 0, self.text_proud)))
        return union(out)

    def check_labels(self) -> list[Check]:
        top = {t.name: t.void for t in self.tools} | {"finger cutout": self.finger_cut}
        x0, y0, _, x1, y1, _ = self.blocks[0].bounding_box()
        top["edge, hinges and latch"] = box(x0 - 5, x1 + 5, y0 - 5, y1 + 5, -TEXT_DEPTH, 0) - self.fitted[0]
        gap, where = min((v.min_gap(self.labels, 3.0), k) for k, v in top.items())
        return [Check("room around the labels", gap >= self.label_gap, f"{gap:.2f} mm, {where}")]

    # ------------------------------------------------ the two halves
    def slab(self, up: int, radius: float, corner: float, pillow: float | None = None) -> Manifold:
        """The lid (up=1) or the bottom (up=-1) as a smooth block. The round edge is an arc that
        ends upright in the walls, and starts at the bed where it leans bed_overhang.

        Across the corner, along the diagonal, it is an arc of its own radius, pillow. In the
        directions between, what is taken off is a mix of the two, so nothing leans further than
        either. At every height the outline is a rectangle with round corners; their radius
        follows. With pillow equal to radius the edge runs around the corner unchanged."""
        high = self.latch.lid_height if up > 0 else self.latch.bottom_height
        pillow = radius if pillow is None else pillow
        lean, diagonal = np.radians(self.bed_overhang), 2 ** 0.5
        assert max(radius, pillow) * np.sin(lean) < high, "the round edge is higher than the wall"

        def taken(r: float, z: float) -> float:
            """What an arc of radius r takes off at this height."""
            above = z - (high - r * float(np.sin(lean)))
            return r - float(np.sqrt(r ** 2 - above ** 2)) if above > 0 else 0.0

        def layer(z: float) -> Manifold:
            inset, across = taken(radius, z), corner * (diagonal - 1) + taken(pillow, z)
            w, d, r = self.length - 2 * inset, self.depth - 2 * inset, max((across - diagonal * inset) / (diagonal - 1), 0.05)
            flat = CrossSection.square((w - 2 * r, d - 2 * r)).offset(r, quality=128)
            return flat.extrude(0.001).translate((-w / 2 + r, inset + r, min(z, high - 0.001)))
        turns = np.sin(np.linspace(0, lean, 25)) - np.sin(lean)
        m = Manifold.batch_hull([layer(z) for z in sorted({0.0, *(high + float(r * t) for r in (radius, pillow) for t in turns)})])
        return m if up > 0 else m.mirror((0, 0, 1))

    @cached_property
    def blocks(self) -> tuple[Manifold, Manifold]:
        """Bottom and lid as smooth blocks."""
        return (self.slab(-1, self.round_bottom, self.corner, self.pillow_bottom),
                self.slab(1, self.round_lid, self.corner, self.pillow_lid))

    @cached_property
    def plain(self) -> tuple[Manifold, Manifold]:
        """Bottom and lid with hinges and latch, before anything is done to the faces between them."""
        # The bevels from the middle: from a side hinge they would not reach the other end.
        assert self.length < 400
        bottom, lid = (m - self.from_hinge(self.hinge.bevel(up)) for m, up in zip(self.blocks, (-1, 1)))
        for x in self.hinge_xs:
            bottom = self.from_hinge(self.hinge.cut_bottom(self.to_hinge(bottom, x), False), x)
            lid = self.from_hinge(self.hinge.cut_lid(self.to_hinge(lid, x), False), x)
        return (self.from_latch(self.latch.cut_bottom(self.to_latch(bottom))),
                self.from_latch(self.latch.cut_lid(self.to_latch(lid))))

    @cached_property
    def fitted(self) -> tuple[Manifold, Manifold]:
        """Bottom and lid, but without room for the tools."""
        return self.plain

    @property
    def air(self) -> float:
        """Between the faces of the halves."""
        return 0.0

    @cached_property
    def lid_voids(self) -> dict[str, Manifold]:
        out = {t.name: self.swept(t) for t in self.tools}
        return out | {"finger cutout": self.finger_cut} if self.finger_in_lid else out

    @cached_property
    def lead_ins(self) -> dict[str, Manifold]:
        """Chamfers around the pockets of all that stands upright: sockets, disk and the ratchet's
        head. What lies flat is round, so it finds its own way in.

        They go around the swept pocket: its front is where a tool's top edge comes in. Those of
        neighbours may run into each other."""
        c = self.lead_in
        out = {}
        for name, v in self.lid_voids.items():
            if name in ("extender", "adapter", "finger cutout"):
                continue
            mouth = v.slice(0.001)
            if name == "ratchet":
                b, dia = mouth.bounds(), inv.RATCHET["head_dia"]
                mouth ^= CrossSection.square((200, 200)).translate((b[2] - 0.85 * dia, 0))
            mouth = mouth.hull()
            # No points at z = 0: rounding errors there can leave a film over the pocket.
            wide = mouth.offset(c, quality=96).extrude(1.001).translate((0, 0, -1))
            out[name] = Manifold.batch_hull([wide, mouth.extrude(0.001).translate((0, 0, c))])
        return out

    @cached_property
    def bottom(self) -> Manifold:
        return self.fitted[0] - union([t.void for t in self.tools] + [self.finger_cut] + ([] if self.engraved else [self.labels]))

    @cached_property
    def thin(self) -> list[tuple[str, Manifold, float]]:
        """What else is cut out of the bottom, near the outside: its name, and how far it has to stay from that."""
        return []

    @cached_property
    def stiff(self) -> Manifold:
        """The bottom without what a tool pushes aside."""
        return self.bottom

    @cached_property
    def lid(self) -> Manifold:
        m = self.relief_margin
        relief = [box(x0 - m, x1 + m, y0 - m, y1 + m, -1, self.relief) for _, x0, y0, x1, y1 in self.label_boxes if self.relief]
        m = self.fitted[1] - union([*self.lid_voids.values(), *self.lead_ins.values(), *relief])
        # Where chamfers meet, facets without any volume can be left over.
        return union([p for p in m.decompose() if p.volume() > 1e-3])

    @cached_property
    def latch_part(self) -> Manifold:
        """Closed, in place."""
        return self.from_latch(self.latch.latch)


# ---------------------------------------------------------------- checks
def thinnest(voids: dict[str, Manifold]) -> tuple[float, str]:
    """The thinnest wall between two voids."""
    names = list(voids)
    found = [(voids[a].min_gap(voids[b], 4.0), f"{a} / {b}")
             for i, a in enumerate(names) for b in names[i + 1:] if {a, b} != {"ratchet", "finger cutout"}]
    return min(found)


def check(c: Case) -> list[Check]:
    """Without tools, only what the hinges and the latch do."""
    h, l = c.hinge, c.latch
    bottom, lid, latch, labels = c.bottom, c.lid, c.latch_part, c.labels
    real = union([t.real for t in c.tools])
    kept = union([bottom, labels, real])        # all that stays put while the lid turns

    def solids() -> list[Check]:
        return [Check(f"{n} is one solid", len(m.decompose()) == 1, f"{m.volume() / 1000:.0f} cm3")
                for n, m in (("bottom", bottom), ("lid", lid), ("latch", latch))]

    def convex() -> list[Check]:
        off = max((abs(union(t.pieces).volume() / t.void.trim_by_plane((0, 0, 1), 0).volume() - 1), t.name) for t in c.tools)
        return [Check("swept pieces match the voids", off[0] < 0.02, f"{off[0]:.1%} apart at most: {off[1]}")]

    def tools() -> list[Check]:
        hit = (real ^ (c.stiff + lid)).volume()
        return [Check("tools fit in the closed case", hit < 0.05, f"{hit:.3f} mm3 overlap")]

    def swing() -> list[Check]:
        angles = [*np.arange(0, 12, 0.5), *np.arange(12, h.open_angle - 0.5, 2), h.open_angle - 1]
        hit, at = max(((c.opened(lid, float(a)) ^ kept).volume(), a) for a in angles)
        over = (c.opened(lid, h.open_angle + 3) ^ kept).volume()
        full = " with all tools and labels in" if c.tools else ""
        return [Check(f"lid opens to {h.open_angle - 1:g} deg{full}", hit < 0.1, f"worst overlap {hit:.3f} mm3 at {at:g} deg"),
                Check("lid stops there", over > 10, f"overlap {over:.0f} mm3 three degrees past {h.open_angle:g}")]

    def clearances() -> list[Check]:
        """The least room between what moves and what stays, over the lid's whole way."""
        ring = both(rod(h.cone_r + 0.2, h.x_knuckle, h.x_knuckle + 4))      # cones and hollows do touch
        r, w = h.radius + 1, h.x_end + 3
        off = 0.02          # stay off the parting plane, where the halves do touch
        angles = [*np.arange(0, 10, 2.0), *np.arange(10, h.open_angle - 1, 10), h.open_angle - 1]
        found = []
        for i, x in enumerate(c.hinge_xs):
            on, base = c.to_hinge(lid, x) - ring, c.to_hinge(bottom, x)
            knuckle = on ^ box(-h.x_knuckle - 0.01, h.x_knuckle + 0.01, -r, r, -r, -off)
            ears = base ^ both(box(h.x_ear - 0.01, h.x_end + 0.01, -r, r, off, r))
            near = on ^ box(-w, w, -3 * r, 3 * r, -3 * r, 3 * r)
            found += [(turn(m, float(a)).min_gap(to, 1.0), f"hinge {i + 1} at {a:g} deg")
                      for m, to in ((knuckle, base), (near, ears)) for a in angles]
        gap, where = min(found)
        least = min(h.radial_gap, h.side_gap, h.end_gap)
        out = [Check("room around the hinges while the lid turns", gap >= least - 0.01, f"{gap:.3f} mm, {where}")]
        if not c.tools:
            return out
        up = {t.name: t.real.trim_by_plane((0, 0, 1), off) for t in c.tools}
        gap, where = min((c.opened(lid, float(a)).min_gap(m, 1.0), f"{k} at {a:g} deg")
                         for a in (0, 1, 3, 6, 10, 15, 20, 30) for k, m in up.items())
        return out + [Check("room around the tools while the lid turns", gap >= CLR / 4 - 0.01, f"{gap:.3f} mm, {where}")]

    def straight() -> list[Check]:
        """Would the sweep have been needed?"""
        plain = c.fitted[1] - union([t.void for t in c.tools])
        hit, at = max(((c.opened(plain, float(a)) ^ real).volume(), a) for a in np.arange(2, 30, 4))
        return [Check("pockets need the sweep", hit > 1, f"straight ones would overlap the tools by {hit:.0f} mm3 at {at:g} deg")]

    def going_on() -> list[Check]:
        ring = [c.from_hinge(both(rod(h.cone_r + 0.2, h.x_knuckle, h.x_knuckle + 4)), x) for x in c.hinge_xs]
        body = c.to_hinge(lid - union(ring))
        there = turn(body, h.insertion_angle)
        way = [c.from_hinge(h.along_slot(there, float(d))) for d in np.arange(0, 14, 0.5)]
        hit = max((m ^ (bottom + labels)).volume() for m in way)
        out = [Check(f"lid goes on at {h.insertion_angle:g} deg", hit < 0.1, f"{hit:.2f} mm3 in the way, cones left out")]
        if c.tools:
            tools = [t.name for t in c.tools if max((m ^ t.real).volume() for m in way) > 0.1]
            out.append(Check("it also does with the tools in", None if tools else True, f"in the way: {', '.join(tools) or 'nothing'}"))
        return out

    def latching() -> list[Check]:
        part, on = l.latch, c.to_latch(lid)
        hit, at = max(((turn(part, float(a)) ^ on).volume(), a) for a in np.arange(l.insertion_angle, l.swing + 0.5, 5))
        out = [Check("latch swings on the lid", hit < 0.05, f"worst overlap {hit:.3f} mm3 at {at:.0f} deg")]
        shell = on - l.cones.scale((1, 1.01, 1.01)) - l.cones
        there = turn(part, l.insertion_angle)
        hit = max((go(there, float(d), l.way_off) ^ shell).volume() for d in np.arange(0, 16, 1))
        out.append(Check("latch goes on the lid", hit < 0.05, f"{hit:.2f} mm3 in the way, cones left out"))
        base = c.to_latch(bottom)
        hit = (part.translate((0, 0, -l.tight - 0.005)) ^ base).volume()
        out.append(Check("latch closes on the bottom", hit < 0.01, f"{hit:.3f} mm3, once pulled tight"))
        hit = max((turn(l.bare, float(a)) ^ base).volume() for a in np.arange(8, l.swing + 0.5, 6))
        out.append(Check("latch clears teeth and post", hit < 0.01, f"{hit:.3f} mm3 from 8 deg on"))
        # Lifting the lid with the latch swung out, and hanging down again once the lid is up.
        ways = [(a, o) for a in (30, 60, 90) for o in (1, 3, 6, 10, 20, 40, 70, h.open_angle - 1)]
        ways += [(0, o) for o in (40, 70, h.open_angle - 1)]
        hit, a, o = max(((c.opened(c.from_latch(turn(part, a)), o) ^ kept).volume(), a, o) for a, o in ways)
        out.append(Check("lid turns with the latch on it", hit < 0.01, f"worst overlap {hit:.3f} mm3, latch at {a:g}, lid at {o:g} deg"))
        return out

    def walls() -> list[Check]:
        low = {t.name: t.void for t in c.tools} | {"finger cutout": c.finger_cut}
        out = []
        for name, voids, block, half, least in (("bottom", low, c.blocks[0], c.plain[0], c.wall), ("lid", c.lid_voids, c.blocks[1], c.plain[1], c.lid_wall)):
            sign = -1 if name == "bottom" else 1
            here = {k: v.trim_by_plane((0, 0, sign), c.air if sign > 0 else 0) for k, v in voids.items()}
            gap, where = thinnest(here)
            out.append(Check(f"{name}: walls between voids", gap >= least, f"{gap:.2f} mm, {where}"))
            x0, y0, z0, x1, y1, z1 = block.bounding_box()
            z0, z1 = (z0, 0.0) if sign < 0 else (c.air, z1)
            taken = box(x0 - 5, x1 + 5, y0 - 5, y1 + 5, z0 - 5 * (sign < 0), z1 + 5 * (sign > 0)) - half
            gap, where = min((v.min_gap(taken, 6.0), k) for k, v in here.items())
            out.append(Check(f"{name}: walls to the outside, hinges and latch", gap >= c.side_wall, f"{gap:.2f} mm, {where}"))
        return out

    def rims() -> list[Check]:
        """What the chamfers leave of the lid's face, up to where it ends."""
        x0, y0, _, x1, y1, z1 = c.blocks[1].bounding_box()
        taken = box(x0 - 5, x1 + 5, y0 - 5, y1 + 5, c.air, z1 + 5) - c.plain[1]
        side, there = min((v.trim_by_plane((0, 0, 1), c.air).min_gap(taken, 6.0), k) for k, v in c.lead_ins.items())
        return [Check("lid: from the chamfers to the outside, hinges and latch", side >= 0.4, f"{side:.2f} mm, {there}")]

    def on_cones(p: np.ndarray) -> np.ndarray:
        """Is it a cone of a hinge? With the lid upside down, and above its round edge."""
        x, y = p[:, 0], -p[:, 1]
        off = np.abs(x[:, None] - np.array(c.hinge_xs))
        cones = ((off > h.x_knuckle) & (off < h.x_end)).any(1) & (y > c.axis_y - h.radius)
        return np.asarray(cones & (p[:, 2] > c.round_lid - l.lid_height))

    def at_latch(p: np.ndarray) -> np.ndarray:
        """Is it where the latch hangs? The same way up."""
        return np.asarray((np.abs(p[:, 0]) < l.width / 2) & (-p[:, 1] < c.latch_deep) & (p[:, 2] > c.round_lid - l.lid_height))

    def printing() -> list[Check]:
        """Only what snaps, bears or holds has to be exact, so only that has to stay within 45 degrees.

        On the cones the chamfer leans most, almost 50 degrees, but only the open lid comes near it."""
        out = []
        most, upside = c.bed_overhang + 1, lid.rotate((180, 0, 0))
        for name, m, limit, where in (("bottom, upright", bottom, most, None), ("lid, upside down", upside, most, None),
                                      ("cones of the hinges", upside, 50, on_cones), ("lid where the latch hangs", upside, 46, at_latch)):
            steep = overhang(m, limit, where)
            out.append(Check(f"overhang of the {name}", None if steep > 0.5 else True, f"{steep:.1f} mm2 leans more than {limit} deg"))
        return out

    with ThreadPoolExecutor(4) as pool:
        wanted = (solids, convex, tools, swing, clearances, straight, going_on, latching, walls, rims, c.check_labels, printing)
        jobs = [pool.submit(f) for f in (wanted if c.tools else (solids, swing, clearances, going_on, latching, printing))]
        return [one for job in jobs for one in job.result()]


# ---------------------------------------------------------------- output
def as_printed(c: Case) -> dict[str, Manifold]:
    """The parts, each the way it lies on the bed. Bottom and labels line up."""
    up = (0, 0, c.latch.bottom_height)
    latch = c.latch.latch.rotate((90, 0, 0))
    out = {"bottom": c.bottom.translate(up)}
    if not c.engraved:
        out["labels"] = c.labels.translate(up)
    out["lid"] = c.lid.rotate((180, 0, 0)).translate((0, c.depth, c.latch.lid_height))
    out["latch"] = latch.translate((0, 0, -latch.bounding_box()[2]))
    return out


def make(c: Case, out: Path) -> None:
    """Export the parts and check the case."""
    out.mkdir(parents=True, exist_ok=True)
    for name, m in as_printed(c).items():
        mesh(m).export(out / f"{name}.stl")      # unlike export(), this leaves it where it is
    print(f"outside {c.length:.1f} x {c.depth:.1f} x {c.latch.bottom_height + c.latch.lid_height:g} mm")
    if not show(check(c)):
        raise SystemExit("some checks failed")


def main() -> None:
    make(Case(), OUT)


if __name__ == "__main__":
    main()
