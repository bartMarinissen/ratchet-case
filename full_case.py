"""The whole case: two halves with three flush hinges, the latch, and the tools' voids.

  uv run --all-groups full_case.py            build, check and export to case/full/

Puts together what the other scripts define: positions from hinge_layout.py, voids from
parts.py, the hinge of hinge_flats.py and the latch of latch_catch.py.

Frame: X to the right from the middle of the case, Y to the back from its front, Z up from
the parting plane. The lid is modelled closed, in place.

The tools stick up to 10 mm out of the bottom, so while the lid turns they would hit the
front of their pockets in it. Those pockets are therefore swept along the lid's way: they
get up to 2.5 mm wider at the parting plane, most for what lies close to the hinges.

How the halves meet: the lid rests on two pads beside the latch and along the back. Its face is
a shallow basin with a thin rim around it. At the front and the sides the edge of the bottom is
a ledge a bit lower than its face; the rim hangs down over the step, just short of the ledge. So
the seam is open by `seam`, but nothing shows through it. At the back there is no ledge: the
rim lies on the bottom's face there, so the groove between the bevels is closed.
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
    CLR, FINGER_CHAMFER, FINGER_DOWN, FINGER_UP, GRAB, LABEL_GAP, PART_Z, SHAFT_EXTRA, TEXT, WALL,
)

OUT = Path(__file__).parent / "case" / "full"


def union(ms: Sequence[Manifold]) -> Manifold:
    return Manifold.batch_boolean(list(ms), OpType.Add)


def flat_union(cs: Sequence[CrossSection]) -> CrossSection:
    return CrossSection.batch_boolean(list(cs), OpType.Add)


def rect(x0: float, x1: float, y0: float, y1: float) -> CrossSection:
    return CrossSection.square((x1 - x0, y1 - y0)).translate((x0, y0))


def plate(c: CrossSection, z0: float, z1: float) -> Manifold:
    return c.extrude(z1 - z0).translate((0, 0, z0))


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
    # Radii of the outside edges; full_case_rounding.py finds how large they can be.
    corner: float = 7.0         # upright edges; more brings the ledge closer to the 5/32 label than to the others
    round_bottom: float = 5.0   # around the underside; more would cut into the latch's teeth
    round_lid: float = 2.9      # around the top; up to 5.5 fits
    # The same across the corners, seen along the diagonal: larger, so they are soft like a pillow's.
    pillow_bottom: float = 13.0 # up to 27 fits, but looks like a boat's hull
    pillow_lid: float = 7.5     # up to 11.5 fits
    bed_overhang: float = 60    # both of these start on the bed at this overhang, not level with it
    label_depth: float = 0.6    # the labels are flush with the bottom's face
    lead_in: float = 1.5        # chamfer around the lid's pockets, for tools that stand a bit off
    disk_lead_in: float = 1.0   # the disk's pocket is shallow
    # Where lid and bottom meet
    basin: float = 1.0          # the lid's face lies this far above the bottom's
    rim: float = 0.8            # width of the rim around it: two lines of a 0.4 mm nozzle
    ledge: float = 0.8          # how far the bottom's edge lies below its face
    seam: float = 0.2           # height of the gap between rim and ledge
    back_seam: float = 0.0      # the same between the rim at the back and the bottom's face: closed
    step_gap: float = 0.3       # between the rim and the step beside the ledge, sideways
    pad: float = 4.0            # width of the pads beside the latch, where the lid rests on the ledge
    pad_depth: float = 6.4      # from the front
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
            low = max(-PART_Z, GRAB - high - CLR)
            void, real = (solid(parts.socket(od, nominal, points, high, clr=c)).translate((0, 0, low)) for c in (CLR, 0.0))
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
        void, real = centred(void, x, y), centred(real, x, y)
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
            m = solid(parts.label(text, size=TEXT, depth=self.label_depth), 0.02, 0.4)
            m = m.rotate((0, 0, 90)) if y1 - y0 > x1 - x0 else m
            out.append(centred(m, (x0 + x1) / 2, (y0 + y1) / 2))
        return union(out)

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

    # ------------------------------------------------ where they meet
    @cached_property
    def face(self) -> CrossSection:
        """The case at the parting plane, up to the hinges' axis: there the bevels start."""
        return self.outline ^ rect(-999, 999, -9, self.axis_y)

    @cached_property
    def outline(self) -> CrossSection:
        """The case at the parting plane, as if there were no bevels."""
        return self.blocks[1].slice(0.0005)

    @cached_property
    def around(self) -> CrossSection:
        """The part of the rim along the outside, but for the back."""
        return self.face - self.outline.offset(-self.rim, quality=96)

    @cached_property
    def skirt(self) -> CrossSection:
        """What of that hangs down over the step. It ends just before the back."""
        return self.around ^ rect(-999, 999, -9, self.axis_y - self.rim - self.step_gap)

    @cached_property
    def back(self) -> CrossSection:
        """The part of the rim along the back, up to where the bevels start."""
        return (self.face ^ rect(-999, 999, self.axis_y - self.rim, 999)) + (self.around - self.skirt)

    def pads(self, grow: float = 0.0) -> CrossSection:
        w = self.latch.width / 2
        return flat_union([rect(min(a, b), max(a, b), -grow, self.pad_depth + grow)
                           for a, b in ((w, w + self.pad + grow), (-w, -w - self.pad - grow))])

    @cached_property
    def rims(self) -> CrossSection:
        """All that the basin leaves: the skirt, the pads, and a rim along the back and around hinges and latch."""
        h, l, t = self.hinge, self.latch, self.rim
        x, y = h.x_end + h.end_gap + t, self.axis_y - h.radius - h.radial_gap - t
        hinges = [rect(at - x, at + x, y, self.axis_y) for at in self.hinge_xs]
        recess = l.snap.radius + float(np.hypot(*l.corner)) + l.snap.radial_gap
        return flat_union([self.skirt, self.pads(), self.back, *hinges, rect(-l.width / 2 - t, l.width / 2 + t, 0, recess + t)])

    @cached_property
    def step(self) -> Manifold:
        """What the ledge takes off the bottom."""
        assert self.ledge - self.seam > self.seam, "the seam shows"
        ring = self.outline - self.outline.offset(-self.rim - self.step_gap, quality=96)
        ring ^= rect(-999, 999, -9, self.axis_y - self.rim)     # further, and its end would show from behind
        return plate(flat_union([ring, self.pads(self.step_gap)]), -self.ledge, 1)

    @cached_property
    def met(self) -> tuple[Manifold, Manifold]:
        """The blocks with ledge, basin and rim. Hinges and latch come after this, so that it
        leaves their cones alone."""
        bottom, lid = self.blocks
        short = self.rims - self.skirt - self.pads() - self.back
        behind = self.back + rect(-999, 999, self.axis_y - 0.01, self.axis_y + 1)   # where the bevel starts, too
        lid -= union([plate(self.face - self.rims, -1, self.basin), plate(short, -1, self.seam), plate(behind, -1, self.back_seam)])
        return bottom - self.step, union([lid, plate(self.skirt, self.seam - self.ledge, 0.1), plate(self.pads(), -self.ledge, 0.1)])

    def fit(self, bottom: Manifold, lid: Manifold) -> tuple[Manifold, Manifold]:
        """Works hinges and latch into them."""
        # The bevels from the middle: from a side hinge they would not reach the other end.
        assert self.length < 400
        bottom, lid = (m - self.from_hinge(self.hinge.bevel(up)) for m, up in zip((bottom, lid), (-1, 1)))
        for x in self.hinge_xs:
            bottom = self.from_hinge(self.hinge.cut_bottom(self.to_hinge(bottom, x), False), x)
            lid = self.from_hinge(self.hinge.cut_lid(self.to_hinge(lid, x), False), x)
        return (self.from_latch(self.latch.cut_bottom(self.to_latch(bottom))),
                self.from_latch(self.latch.cut_lid(self.to_latch(lid))))

    @cached_property
    def fitted(self) -> tuple[Manifold, Manifold]:
        """Bottom and lid with hinges and latch, but without room for the tools."""
        return self.fit(*self.met)

    @cached_property
    def outer(self) -> tuple[Manifold, Manifold]:
        """The same with flat faces, without ledge and basin: to measure walls from."""
        return self.fit(*self.blocks)

    @cached_property
    def lid_voids(self) -> dict[str, Manifold]:
        return {t.name: self.swept(t) for t in self.tools} | {"finger cutout": self.finger_cut}

    @cached_property
    def lead_ins(self) -> dict[str, Manifold]:
        """Chamfers around the pockets of all that stands upright: sockets, disk and the ratchet's
        head. What lies flat is round, so it finds its own way in.

        They start at the floor of the basin and go around the swept pocket: its front is where a
        tool's top edge comes in. Those of neighbours may run into each other."""
        z, out = self.basin, {}
        for name, v in self.lid_voids.items():
            if name in ("extender", "adapter", "finger cutout"):
                continue
            c = self.disk_lead_in if name == "driver disk" else self.lead_in
            mouth = v.slice(z)
            if name == "ratchet":
                b, dia = mouth.bounds(), inv.RATCHET["head_dia"]
                mouth ^= CrossSection.square((200, 200)).translate((b[2] - 0.85 * dia, 0))
            mouth = mouth.hull()
            wide = mouth.offset(c, quality=96)
            out[name] = Manifold.batch_hull([plate(wide, z - 0.001, z), plate(mouth, z + c, z + c + 0.001)])
        return out

    @cached_property
    def bottom(self) -> Manifold:
        return self.fitted[0] - union([t.void for t in self.tools] + [self.finger_cut, self.labels])

    @cached_property
    def lid(self) -> Manifold:
        m = self.fitted[1] - union([*self.lid_voids.values(), *self.lead_ins.values()])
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
    h, l = c.hinge, c.latch
    bottom, lid, latch, labels = c.bottom, c.lid, c.latch_part, c.labels
    real = union([t.real for t in c.tools])
    kept = union([bottom, labels, real])        # all that stays put while the lid turns
    hinge_cones = union([c.from_hinge(both(rod(h.cone_r + 0.2, h.x_knuckle, h.x_knuckle + 4)), x) for x in c.hinge_xs])

    def solids() -> list[Check]:
        return [Check(f"{n} is one solid", len(m.decompose()) == 1, f"{m.volume() / 1000:.0f} cm3")
                for n, m in (("bottom", bottom), ("lid", lid), ("latch", latch))]

    def convex() -> list[Check]:
        off = max((abs(union(t.pieces).volume() / t.void.trim_by_plane((0, 0, 1), 0).volume() - 1), t.name) for t in c.tools)
        return [Check("swept pieces match the voids", off[0] < 0.02, f"{off[0]:.1%} apart at most: {off[1]}")]

    def tools() -> list[Check]:
        hit = (real ^ (bottom + lid)).volume()
        return [Check("tools fit in the closed case", hit < 0.05, f"{hit:.3f} mm3 overlap")]

    def swing() -> list[Check]:
        angles = [*np.arange(0, 12, 0.5), *np.arange(12, h.open_angle - 0.5, 2), h.open_angle - 1]
        hit, at = max(((c.opened(lid, float(a)) ^ kept).volume(), a) for a in angles)
        over = (c.opened(lid, h.open_angle + 3) ^ kept).volume()
        return [Check(f"lid opens to {h.open_angle - 1:g} deg with all tools and labels in", hit < 0.1, f"worst overlap {hit:.3f} mm3 at {at:g} deg"),
                Check("lid stops there", over > 10, f"overlap {over:.0f} mm3 three degrees past {h.open_angle:g}")]

    def straight() -> list[Check]:
        """Would the sweep have been needed?"""
        plain = c.outer[1] - union([t.void for t in c.tools])
        hit, at = max(((c.opened(plain, float(a)) ^ real).volume(), a) for a in np.arange(2, 30, 4))
        return [Check("pockets need the sweep", hit > 1, f"straight ones would overlap the tools by {hit:.0f} mm3 at {at:g} deg")]

    def going_on() -> list[Check]:
        body = c.to_hinge(lid - hinge_cones)
        there = turn(body, h.insertion_angle)
        hit = max((c.from_hinge(h.along_slot(there, float(d))) ^ kept).volume() for d in np.arange(0, 14, 0.5))
        return [Check(f"lid goes on at {h.insertion_angle:g} deg", hit < 0.1, f"{hit:.2f} mm3 in the way, cones left out")]

    def latching() -> list[Check]:
        part, on = l.latch, c.to_latch(lid)
        hit, at = max(((turn(part, float(a)) ^ on).volume(), a) for a in np.arange(l.insertion_angle, l.swing + 0.5, 5))
        out = [Check("latch swings on the lid", hit < 0.05, f"worst overlap {hit:.3f} mm3 at {at:.0f} deg")]
        shell = on - l.cones.scale((1, 1.01, 1.01)) - l.cones
        there = turn(part, l.insertion_angle)
        hit = max((go(there, float(d), l.way_off) ^ shell).volume() for d in np.arange(0, 16, 1))
        out.append(Check("latch goes on the lid", hit < 0.05, f"{hit:.2f} mm3 in the way, cones left out"))
        base = c.to_latch(bottom)
        hit = (part.translate((0, 0, -l.preload - 0.005)) ^ base).volume()
        out.append(Check("latch closes on the bottom", hit < 0.01, f"{hit:.3f} mm3, once pulled tight"))
        hit = max((turn(l.bare, float(a)) ^ base).volume() for a in np.arange(8, l.swing + 0.5, 6))
        out.append(Check("latch clears teeth and post", hit < 0.01, f"{hit:.3f} mm3 from 8 deg on"))
        return out

    def walls() -> list[Check]:
        low = {t.name: t.void for t in c.tools} | {"finger cutout": c.finger_cut}
        out = []
        for name, voids, block, half, least in (("bottom", low, c.blocks[0], c.outer[0], WALL - 0.05), ("lid", c.lid_voids, c.blocks[1], c.outer[1], 1.2)):
            sign = -1 if name == "bottom" else 1
            here = {k: v.trim_by_plane((0, 0, sign), 0) for k, v in voids.items()}
            gap, where = thinnest(here)
            out.append(Check(f"{name}: walls between voids", gap >= least, f"{gap:.2f} mm, {where}"))
            x0, y0, z0, x1, y1, z1 = block.bounding_box()
            z0, z1 = (z0, 0.0) if sign < 0 else (0.0, z1)
            taken = box(x0 - 5, x1 + 5, y0 - 5, y1 + 5, z0 - 5 * (sign < 0), z1 + 5 * (sign > 0)) - half
            gap, where = min((v.min_gap(taken, 6.0), k) for k, v in here.items())
            out.append(Check(f"{name}: walls to the outside, hinges and latch", gap >= 1.8, f"{gap:.2f} mm, {where}"))
        gap, where = min((v.min_gap(c.step, 6.0), k) for k, v in low.items())
        out.append(Check("bottom: walls beside the ledge", gap >= WALL - 0.05, f"{gap:.2f} mm, {where}"))
        return out

    def rims() -> list[Check]:
        """Do pockets and chamfers leave the rim whole?"""
        whole = plate(c.rims, 0, c.basin)
        side, there = min((v.min_gap(whole, 6.0), k) for k, v in (c.lid_voids | c.lead_ins).items())
        cut = sum((v ^ whole).volume() for v in c.lead_ins.values())
        return [Check("lid: pockets and chamfers stay off the rim", cut < 0.01, f"{cut:.3f} mm3 taken off it; nearest {side:.2f} mm, {there}")]

    def meeting() -> list[Check]:
        """Closed, the lid may only touch on its pads and along the back."""
        body = lid - hinge_cones
        on = c.pads(0.01)
        touch = (body.translate((0, 0, -0.01)) ^ bottom).slice(-c.ledge - 0.005)
        behind = (body.translate((0, 0, -c.back_seam - 0.01)) ^ bottom).slice(-0.005) ^ c.back
        ears = 3 * 2 * (h.x_end + h.end_gap)
        long = (behind.area() / c.rim + ears) / (c.back.area() / c.rim)
        rest = (body.translate((0, 0, -c.seam + 0.01)) ^ kept) - plate(on, -9, 9) - plate(c.back.offset(0.3), -9, 9)
        out = [Check("lid rests on the pads", touch.area() > 40 and (touch - on).area() < 0.01, f"{touch.area():.0f} mm2"),
               Check("and along the back" if c.back_seam == 0 else f"back closed but for {c.back_seam:g} mm", long > 0.99, f"{long:.1%} of its length, hinges included"),
               Check("and nowhere else", rest.volume() < 0.01, f"{rest.volume():.3f} mm3 in the way of the lid, {c.seam - 0.01:g} mm lower")]
        # Sideways, what hangs down; the hinges have less play than this, so not beside them.
        hangs = lid.trim_by_plane((0, 0, -1), 0.05).trim_by_plane((0, -1, 0), -c.axis_y + h.radius + 1).translate((0, 0, 0.05))
        by = c.step_gap - 0.02
        hit = max((hangs.translate((x, y, 0)) ^ bottom).volume() for x, y in ((by, 0), (-by, 0), (0, by), (0, -by)))
        out.append(Check("room beside the step", hit < 0.01, f"{hit:.3f} mm3 overlap with the lid {by:g} mm off to any side"))
        cones = [c.from_hinge(h.cones, x) for x in c.hinge_xs]
        cones.append(c.from_latch(l.cones) ^ box(-l.width / 2, l.width / 2, -9, 30, -9, 30))
        gone = sum((m - lid).volume() for m in cones)
        out.append(Check("cones of hinges and latch are whole", gone < 0.01, f"{gone:.3f} mm3 missing"))
        return out

    def label_gaps() -> list[Check]:
        top = {t.name: t.void for t in c.tools} | {"finger cutout": c.finger_cut}
        x0, y0, _, x1, y1, _ = c.blocks[0].bounding_box()
        top["edge, hinges and latch"] = box(x0 - 5, x1 + 5, y0 - 5, y1 + 5, -c.label_depth, 0) - c.fitted[0]
        gap, where = min((v.min_gap(labels, 3.0), k) for k, v in top.items())
        return [Check("room around the labels", gap >= LABEL_GAP - 0.1, f"{gap:.2f} mm, {where}")]

    def printing() -> list[Check]:
        out = []
        most = c.bed_overhang + 1
        above = lid.rotate((180, 0, 0)).trim_by_plane((0, 0, 1), c.round_lid - l.lid_height)
        limits = (("bottom, upright", bottom, most), ("lid, upside down", lid.rotate((180, 0, 0)), most),
                  ("lid above its round edge", above, 46))
        for name, m, limit in limits:
            steep = overhang(m, limit)
            out.append(Check(f"overhang of the {name}", None if steep > 0.5 else True, f"{steep:.1f} mm2 leans more than {limit} deg"))
        return out

    with ThreadPoolExecutor(4) as pool:
        jobs = [pool.submit(f) for f in (solids, convex, tools, swing, straight, going_on, latching, walls, rims, meeting, label_gaps, printing)]
        return [one for job in jobs for one in job.result()]


# ---------------------------------------------------------------- output
def save(m: Manifold, name: str) -> None:
    """Unlike export(), leaves it where it is: bottom and labels have to line up."""
    mesh(m).export(OUT / name)


def main() -> None:
    c = Case()
    OUT.mkdir(parents=True, exist_ok=True)
    up = (0, 0, c.latch.bottom_height)
    save(c.bottom.translate(up), "bottom.stl")
    save(c.labels.translate(up), "labels.stl")
    save(c.lid.rotate((180, 0, 0)).translate((0, c.depth, c.latch.lid_height)), "lid.stl")
    latch = c.latch.latch.rotate((90, 0, 0))
    save(latch.translate((0, 0, -latch.bounding_box()[2])), "latch.stl")
    print(f"outside {c.length:.1f} x {c.depth:.1f} x {c.latch.bottom_height + c.latch.lid_height:g} mm")
    if not show(check(c)):
        raise SystemExit("some checks failed")


if __name__ == "__main__":
    main()
