"""Two-part snap hinge. Every size is a setting of Hinge, below.

  uv run hinge_flats.py                              build and check the test pair
  uv run hinge_flats.py rim=1.0 insertion_angle=20   the same with other settings
  uv run hinge_plate.py rim=0.8,0.9,1.0              several variants on one plate
  uv run hinge_draw.py                               drawings with sizes

The lid has a solid knuckle with a cone on each end; the bottom has two ears, closed
on the outside, with hollows the cones turn in. A slot as deep as the cone leads out
of each hollow, where the closed lid covers it. Each cone has two flats that let it
into the slot only with the lid at insertion_angle; at any other angle it is too wide.

Two snaps build up evenly on the way in and let go together at the end:
  flats   slot and flats have the same straight taper, so they press evenly over
          their whole surface
  points  the groove for the cone's point gets shallower towards the hollow

hinge_shapes.py explains the hinge frame.
"""
import sys
from collections.abc import Callable
from dataclasses import dataclass, fields, replace
from functools import cached_property
from pathlib import Path
from typing import NamedTuple

import numpy as np
from manifold3d import CrossSection, Manifold

from hinge_shapes import across_slot, along_x, both, box, export, go, mesh, rod, turn

OUT = Path(__file__).parent / "case" / "hinge_test_flats"


@dataclass(frozen=True)
class Hinge:
    """Settings in mm and degrees. An overlap counts both sides together."""
    # Size
    diameter: float = 8.0           # of the ears, and so of the whole hinge
    rim: float = 0.9                # ring of ear around the cone
    knuckle_width: float = 6.0      # along the axis
    ear_width: float = 5.0          # along the axis, each
    # Movement
    open_angle: float = 105         # the bevelled rear edges then meet and stop the lid
    bevel_shift: float = 0          # degrees the lid is bevelled less than half of that, and the bottom more
    insertion_angle: float = 30     # lid angle at which the cones fit the slots
    slot_lean: float = 15           # how far the slots lean forward from straight up; negative: backward
    # Snap
    flats_overlap: float = 0.3      # squeeze across the flats just before home
    flats_travel_share: float = 0.8     # distance from home where that squeeze starts, as a share of the radius
    points_overlap: float = 0.1     # squeeze on the two points just before home
    points_travel_share: float = 0.8    # the same for that squeeze
    slot_share: float = 0.4714      # slot width as a share of the hollow's diameter
    # Clearance
    radial_gap: float = 0.25        # around the knuckle and around the ears
    side_gap: float = 0.125         # knuckle to ear, each side
    end_gap: float = 0.15           # outer end of the ears to the lid
    cone_gap: float = 0.0           # cone to hollow, along the axis
    hollow_angle: float = 90
    cone_angle: float = 88          # sharper than the hollow, so the points touch first
    crease: float = 0.0             # radius of a round groove at the foot of the cone: room for the edge of the ear
    ear_round: float = 0.0          # radius of the ear's edge around the hollow, next to that groove
    # Against cones and hollows that do not print round. In mm at the wide end, per side; nothing at the points
    cone_flat: float = 0.0          # cones less high, both above and below
    cone_under: float = 0.0         # the same only on the side that faces the bed, the upper one when closed
    hollow_wide: float = 0.0        # hollows wider to the front and the rear
    # Room for the open lid, only where the closed one touches nothing. In mm, square to the surface
    ear_room: float = 0.0           # in the ears, where they look at the rear flats of the closed cones
    cone_room: float = 0.0          # on the cones, where the closed ones look into the slots; not at their foot
    # Chamfer on the edge of the cone that hangs lowest in the print: its upper round, where the rear flat starts.
    # In mm where the ear begins; it runs out to nothing at the point
    edge_width: float = 0.0         # along the round
    edge_depth: float = 0.0         # at the edge
    knuckle_inset: float = 0.1      # knuckle radius smaller than the ears' by this
    way_in_gap: float = 0.1         # least room between the knuckle's flat and the bottom while going in
    # Test pair
    ear_chamfer: float = 0.6
    wall: float = 3.0               # material left around the hinge

    def __post_init__(self) -> None:
        for ok, problem in (
                (0 < self.rim < self.radius, "rim must be between 0 and half the diameter"),
                (self.ear_width >= self.depth + 0.4, f"ear_width must be at least {self.depth + 0.4:.1f}, "
                                                     "or the points poke through"),
                (0 <= self.insertion_angle <= self.open_angle, "insertion_angle must be between closed and open"),
                (self.flats_travel > 0 and self.points_travel > 0, "travel must be more than 0"),
                (0 < self.slot_share < 0.8, "slot_share must be between 0 and 0.8")):
            if not ok:
                raise ValueError(problem)

    # ------------------------------------------------ sizes that follow
    @property
    def radius(self) -> float:
        """Of the ears. The rear face of the case touches them."""
        return self.diameter / 2

    @property
    def flats_travel(self) -> float:
        return self.flats_travel_share * self.radius

    @property
    def points_travel(self) -> float:
        return self.points_travel_share * self.radius

    @property
    def hollow_r(self) -> float:
        return self.radius - self.rim

    @property
    def depth(self) -> float:
        """Of the hollow, from the end of the knuckle; also the length of the cone."""
        return self.hollow_r / float(np.tan(np.radians(self.hollow_angle / 2)))

    @property
    def cone_r(self) -> float:
        return self.depth * float(np.tan(np.radians(self.cone_angle / 2)))

    @property
    def knuckle_r(self) -> float:
        return self.radius - self.knuckle_inset

    @property
    def x_knuckle(self) -> float:
        return self.knuckle_width / 2

    @property
    def x_ear(self) -> float:
        return self.x_knuckle + self.side_gap

    @property
    def x_end(self) -> float:
        return self.x_ear + self.ear_width

    @property
    def way_out(self) -> float:
        """Direction of the slot in the YZ plane, as in go()."""
        return 90 + self.slot_lean

    @property
    def lid_bevel(self) -> float:
        """Angle of the lid's rear bevel above the parting plane; the bottom's is the rest."""
        return self.open_angle / 2 - self.bevel_shift

    @property
    def flat_lean(self) -> float:
        """How far the flats lean from vertical when the lid is printed upside down."""
        total = abs(self.slot_lean + self.insertion_angle) % 180
        return min(total, 180 - total)

    @property
    def slot_mouth(self) -> float:
        """Distance from the axis at which the slot meets the hollow, at the ear's face."""
        face = self.hollow_r * (1 - (self.side_gap - self.cone_gap) / self.depth)
        return float(np.sqrt(face ** 2 - (self.slot_share * self.hollow_r) ** 2))

    def half_slot(self, u: float) -> float:
        """Half the slot's width at a distance u from the axis."""
        taper = self.flats_overlap / 2 / self.flats_travel
        return self.slot_share * self.hollow_r + taper * (u - self.slot_mouth)

    def half_flats(self, u: float) -> float:
        """Half the cone's width across its flats; same taper as the slot."""
        return self.half_slot(u) + self.flats_overlap / 2

    # ------------------------------------------------ parts
    def along_slot(self, m: Manifold, dist: float) -> Manifold:
        """m moved out along the slot."""
        return go(m, dist, self.way_out)

    def cone(self, r: float, shift: float = 0.0) -> Manifold:
        """The +X cone or its hollow, by the radius of its base; it runs on inward.

        A facet per degree, so cone and hollow stay in step as the lid turns."""
        k = 1.0
        return Manifold.cylinder(self.depth + k, r * (self.depth + k) / self.depth, 0, 360).rotate(
            (0, 90, 0)).translate((self.x_knuckle - k + shift, 0, 0))

    def back(self, room: float, angle: float) -> float:
        """Shift along the axis that moves the surface of a cone by room, square to it."""
        return room / float(np.sin(np.radians(angle / 2)))

    def slot(self) -> Manifold:
        """The +X slot; its bottom is a groove for the point of the cone."""
        far, near = self.half_slot(self.diameter + 1), self.half_slot(0)
        sides = across_slot([(0, -near), (self.diameter + 1, -far), (self.diameter + 1, far), (0, near)],
                            self.x_ear - 1, self.x_end + 1, self.way_out)
        end, out = -self.points_overlap / 2, 15
        rise = self.points_overlap / 2 / self.points_travel * out
        return sides ^ Manifold.batch_hull([self.cone(self.hollow_r, end),
                                            self.along_slot(self.cone(self.hollow_r, end + rise), out)])

    @cached_property
    def ears(self) -> Manifold:
        r, x0, x1, c = self.radius, self.x_ear, self.x_end, self.ear_chamfer
        foot = box(x0, x1, -r, r, -self.foot, 0) - self.bevel(-1)
        disc = rod(r, x0, x1 - c) + Manifold.cylinder(c, r, r - c, 128).rotate((0, 90, 0)).translate((x1 - c, 0, 0))
        hollow = self.cone(self.hollow_r, self.cone_gap).scale((1, 1 + self.hollow_wide / self.hollow_r, 1))
        if self.ear_room:
            far = self.diameter + 1
            lead, trail = self.half_flats(-far) + 0.1, self.half_flats(far) + 0.1   # just clear of where the cone rests
            behind = across_slot([(-far, -far), (far, -far), (far, -trail), (-far, -lead)], 0, 20,
                                 self.way_out + self.insertion_angle)
            hollow += behind ^ self.cone(self.hollow_r, self.cone_gap + self.back(self.ear_room, self.hollow_angle))
        return both(foot + disc - hollow - self.slot() - self.ear_edge)

    @cached_property
    def ear_edge(self) -> Manifold:
        """What rounding the +X ear's edge around the hollow takes off."""
        if not self.ear_round:
            return Manifold()
        r, x, at = self.ear_round, self.x_ear, self.hollow_r - self.side_gap + self.cone_gap     # radius of the edge
        a = np.radians(90 - self.hollow_angle / 2)      # between the ear's face and the hollow, seen from the air
        back = r * float(np.tan(a / 2))                 # from the edge to where the rounding starts, on both
        corner = CrossSection([[(at, x), (at + back, x), (at - back * float(np.cos(a)), x + back * float(np.sin(a)))]])
        ring = corner - CrossSection.circle(r, 48).translate((at + back, x + r))
        return ring.revolve(360).rotate((0, 90, 0))

    @cached_property
    def cones(self) -> Manifold:
        """Both cones, for the closed lid."""
        far = self.diameter + 1
        lead, trail = self.half_flats(-far), self.half_flats(far)
        flats = across_slot([(-far, -lead), (far, -trail), (far, trail), (-far, lead)], -20, 20, self.way_out)
        whole = self.cone(self.cone_r).trim_by_plane((1, 0, 0), self.x_knuckle - 0.01)
        if self.crease:     # around the edge of the ear; round, because a sharp corner there would weaken the cone
            edge = (self.hollow_r - self.side_gap + self.cone_gap, self.x_ear)
            whole -= CrossSection.circle(self.crease, 64).translate(edge).revolve(360).rotate((0, 90, 0))
        if self.cone_room:
            near, wide = self.half_slot(0) - 0.1, self.half_slot(far) - 0.1     # just clear of the edges of the slot
            # Nearer the axis than 0.2 the closed cone still rests, and its foot, where it is loaded most, stays whole.
            top = across_slot([(0.2, -near), (far, -wide), (far, wide), (0.2, near)], 0, 20, self.way_out)
            top ^= rod(self.hollow_r - 0.6, 0, 20)
            whole = whole - top + (whole ^ self.cone(self.cone_r, -self.back(self.cone_room, self.cone_angle)))
        for z, off in ((1, self.cone_flat + self.cone_under), (-1, self.cone_flat)):
            if off:     # high and low are those of the closed lid, as it is printed
                low = whole.scale((1, 1, 1 - off / self.cone_r))
                whole = low.trim_by_plane((0, 0, z), 0) + whole.trim_by_plane((0, 0, -z), 0)
        if self.edge_width and self.edge_depth:
            whole = self.edge_off(whole)
        return both(turn(flats, -self.insertion_angle) ^ whole)

    def edge_off(self, cone: Manifold) -> Manifold:
        """The +X cone without its rear upper edge, cut by a plane through its point."""
        tip = self.x_knuckle + self.depth
        r = self.cone_r * (tip - self.x_ear) / self.depth
        u = r
        for _ in range(20):     # where the flat meets the round
            u = float(np.sqrt(r ** 2 - self.half_flats(u) ** 2))
        edge = np.radians(self.way_out + self.insertion_angle) - np.arctan2(self.half_flats(u), u)
        start = edge + self.edge_width / r
        a = r * np.array([np.cos(start), np.sin(start)])
        b = (r - self.edge_depth) * np.array([np.cos(edge), np.sin(edge)])
        along = (b - a) / np.linalg.norm(b - a)
        out = np.array([along[1], -along[0]])
        out *= np.sign(out @ a)
        slope = float(out @ a) / (tip - self.x_ear)
        size = float(np.hypot(slope, 1))
        return cone.trim_by_plane((-slope / size, float(-out[0]) / size, float(-out[1]) / size), -slope * tip / size)

    @property
    def foot(self) -> float:
        """How far the ears reach down into the bottom."""
        return self.radius + 2.5

    def bevel(self, up: int, half: float = 200) -> Manifold:
        """Takes the rear edge off a half, so the lid can swing to open_angle."""
        far = self.radius + 5
        z = up * float(np.tan(np.radians(self.lid_bevel if up > 0 else self.open_angle - self.lid_bevel))) * far
        wedge = [(0.0, 0.0), (far, 0.0), (far, z)]
        return along_x(wedge if up > 0 else wedge[::-1], -half, half)

    def cut_bottom(self, m: Manifold, bevel: bool = True) -> Manifold:
        """Bottom half with this hinge worked in; m must reach y = radius and z = 0.

        The bevel runs along the whole rear edge. For a second hinge on the same case
        pass bevel=False, or it cuts into the first."""
        m = m - self.bevel(-1) if bevel else m
        r = self.radius
        space = both(box(self.x_ear, self.x_end, -r, r + 5, -self.foot, r + 5))
        # No wider than the closed lid needs, also with slots that lean forward: see knuckle.
        room = rod(self.knuckle_r + self.radial_gap, -self.x_ear, self.x_ear)
        return m - Manifold.batch_hull([room, go(room, 15, min(90.0, self.way_out))]) - space + self.ears

    @cached_property
    def knuckle(self) -> Manifold:
        """The lid's, closed. With slots that lean over 15 degrees forward a round one would need a groove
        in front of the hinge to go in. Instead it gets a flat, along the slot, that just passes the edge there."""
        whole = rod(self.knuckle_r, -self.x_knuckle, self.x_knuckle)
        if self.slot_lean <= 0:
            return whole
        passes = (self.knuckle_r + self.radial_gap) * float(np.cos(np.radians(self.slot_lean))) - self.way_in_gap
        a = np.radians(self.way_out + self.insertion_angle)     # the flat faces the other way: down and forward
        return whole.trim_by_plane((0, float(np.sin(a)), -float(np.cos(a))), -passes)

    def cut_lid(self, m: Manifold, bevel: bool = True) -> Manifold:
        """Closed lid with this hinge worked in; see cut_bottom()."""
        m = m - self.bevel(1) if bevel else m
        room = rod(self.radius + self.radial_gap, self.x_knuckle, self.x_end + self.end_gap)
        # The ears leave it along the slot too; seen from the closed lid that is this way.
        away = go(room, 15, self.way_out + self.insertion_angle + 180)
        return m - both(Manifold.batch_hull([room, away])) + self.knuckle + self.cones

    def test_block(self, z_out: float) -> Manifold:
        """Just enough of the case around the hinge to hold it; outer edges chamfered."""
        c, w, rear = 1.0, self.x_end + self.wall, self.radius
        y, z = self.front, z_out - np.sign(z_out) * c
        return Manifold.batch_hull([
            box(-w + c, w - c, y + c, rear - c, min(0, z_out), max(0, z_out)),
            box(-w + c, w - c, y, rear, min(0, z), max(0, z)),
            box(-w, w, y + c, rear - c, min(0, z), max(0, z))])

    @property
    def front(self) -> float:
        """Front face of the test blocks."""
        return -(self.knuckle_r + self.radial_gap + self.wall)

    @cached_property
    def bottom(self) -> Manifold:
        return self.cut_bottom(self.test_block(-self.foot - 1))

    @cached_property
    def lid(self) -> Manifold:
        """In place on the closed bottom; print it upside down."""
        return self.cut_lid(self.test_block(self.radius + 4))


# ---------------------------------------------------------------- checks
class Check(NamedTuple):
    what: str
    ok: bool | None     # None: a warning only
    detail: str


def smallest(clear: Callable[[float], bool], most: float) -> float:
    """The smallest shift that makes things clear, 0 if they already are."""
    if clear(0.0):
        return 0.0
    lo, hi = 0.0, most
    while hi - lo > 0.002:
        mid = (lo + hi) / 2
        lo, hi = (lo, mid) if clear(mid) else (mid, hi)
    return hi


def flats_blocked(h: Hinge, lid_angle: float, dist: float) -> float:
    """How far the slot's sides are in the way of the +X cone here, both together."""
    c = h.along_slot(turn(h.cones, lid_angle), dist).trim_by_plane((1, 0, 0), 0)
    sides_end = h.x_knuckle + h.depth * (1 - h.slot_share) - 0.1    # not the point: see points_blocked()
    c = c.trim_by_plane((-1, 0, 0), -sides_end)
    a = np.radians(h.way_out)
    n = np.array([0, -np.sin(a), np.cos(a)])
    ear = h.ears.trim_by_plane((1, 0, 0), 0)
    one, two = (ear.trim_by_plane(tuple(s * n), 0) for s in (1, -1))
    return smallest(lambda s: bool((one.translate(tuple(n * s / 2)) ^ c).volume()
                                   + (two.translate(tuple(-n * s / 2)) ^ c).volume() < 1e-5), h.diameter)


def points_blocked(h: Hinge, dist: float) -> float:
    """How far the grooves are in the way of the points here, both together."""
    far = h.diameter + 1
    strip = across_slot([(-far, -0.4), (far, -0.4), (far, 0.4), (-far, 0.4)], h.x_knuckle - 1, h.x_end, h.way_out)
    point = h.along_slot(turn(h.cones, h.insertion_angle) ^ strip, dist)
    return 2 * smallest(lambda s: bool((point.translate((-s, 0, 0)) ^ h.ears).volume() < 1e-6), 1.0)


def blocked_at(h: Hinge, lid_angle: float) -> float:
    """What keeps the cones in at this lid angle: the worst place on the way out."""
    return max(flats_blocked(h, lid_angle, d) for d in (0.3, 0.6, 1.0, 1.5, 2.0, 3.0, 4.0))


def play(h: Hinge) -> float:
    """How far the cones can shift in their hollows, at worst."""
    def free(lid_angle: float, way: float) -> float:
        c, reached = turn(h.cones, lid_angle), 0.0
        for d in (0.02, 0.05, 0.1, 0.15, 0.2, 0.3):
            if (go(c, d, way) ^ h.ears).volume() > 1e-3:
                break
            reached = d
        return reached
    return max(free(t, a) for t in sorted({0, 20, 45, 70, h.open_angle, h.insertion_angle}) for a in range(0, 360, 15))


def overhang(m: Manifold, limit: float = 46, where: Callable[[np.ndarray], np.ndarray] | None = None) -> float:
    """Area of the undersides that lean out more than limit degrees, printed as it stands.

    The face on the bed does not count. where says which points do, if not all."""
    t = mesh(m)
    steep = t.face_normals[:, 2] < -np.sin(np.radians(limit))
    steep &= t.triangles_center[:, 2] > t.bounds[0, 2] + 0.01
    if where is not None:
        steep &= where(t.triangles_center)
    return float(t.area_faces[steep].sum())


def check(h: Hinge) -> list[Check]:
    out: list[Check] = []

    def add(what: str, ok: object, detail: str) -> None:
        out.append(Check(what, bool(ok), detail))

    for name, m in (("bottom", h.bottom), ("lid", h.lid)):
        add(f"{name} is one solid", len(m.decompose()) == 1, f"{m.volume() / 1000:.1f} cm3")
    hit, at = max(((turn(h.lid, t) ^ h.bottom).volume(), t) for t in np.arange(0, h.open_angle - 0.5, 1.0))
    add(f"turns freely to {h.open_angle - 1:g} deg", hit < 0.05, f"worst overlap {hit:.3f} mm3 at {at:.0f} deg")
    hit = (turn(h.lid, h.open_angle + 4) ^ h.bottom).volume()
    add(f"stops at {h.open_angle:g} deg", hit > 1, f"overlap {hit:.0f} mm3 four degrees further")

    body = turn(h.lid - both(rod(h.cone_r + 0.2, h.x_knuckle, h.x_knuckle + 4)), h.insertion_angle)
    hit = max((h.along_slot(body, float(d)) ^ h.bottom).volume() for d in np.arange(0, 16, 0.5))
    add(f"body clear going in at {h.insertion_angle:g} deg", hit < 0.05, f"{hit:.2f} mm3 in the way")
    path = np.r_[0, 0.05, np.arange(0.1, 1, 0.1), np.arange(1, h.diameter + 1, 0.25)]
    snaps: list[tuple[str, Callable[[float], float], float]] = [
        ("flats", lambda d: flats_blocked(h, h.insertion_angle, d), h.flats_overlap),
        ("points", lambda d: points_blocked(h, d), h.points_overlap)]
    for what, blocked, wanted in snaps:
        over = np.array([blocked(float(d)) for d in path])
        if wanted == 0:
            add(f"no snap of the {what}", over.max() < 0.02, f"{over.max():.2f} mm")
            continue
        last, start = path[over >= 0.9 * over.max()].min(), path[over > 0.005].max(initial=0)
        add(f"snap of the {what}", over[0] < 0.01 and abs(over.max() - wanted) < max(0.02, 0.12 * wanted) and last < 0.25,
            f"{over.max():.2f} mm, starts {start:.1f} mm before home, lets go in the last {last:.2f} mm")

    hold = {t: blocked_at(h, t) for t in sorted({*range(0, int(h.open_angle) + 1, 10), int(h.open_angle)})}
    away = min(v for t, v in hold.items() if abs(t - h.insertion_angle) >= 20)
    add("held at other angles", away > 3 * h.flats_overlap,
        "blocked by " + ", ".join(f"{v:.1f} at {t}" for t, v in hold.items()))
    loose = play(h)
    add("little play", loose < 0.2 + h.cone_gap, f"{loose:.2f} mm at most")
    seen = (rod(h.radius, h.x_ear, h.x_end) - rod(h.hollow_r, h.x_ear, h.x_end)) ^ h.bevel(1)
    add("slot hidden when closed", (h.slot() ^ seen).volume() < 1e-3, "none of it may show in the open rear bevel")
    # Not the round underside of the ears themselves, which leans up to the bottom's bevel.
    steep = overhang(h.ears.trim_by_plane((0, 0, 1), -0.7 * h.radius))
    # Nothing starts in the air, but at 60 degrees layers of 0.2 mm reach up to 0.46 mm past the one below.
    out.append(Check("slots print without support", True if steep < 0.05 else None if abs(h.slot_lean) <= 65 else False,
                     f"{steep:.2f} mm2 leans more than 45 deg, the slots {abs(h.slot_lean):g}"))
    out.append(Check("flats print without support", True if h.flat_lean <= 46 else None,
                     f"they lean {h.flat_lean:g} deg (slot_lean + insertion_angle)"))
    return out


def show(checks: list[Check]) -> bool:
    for c in checks:
        print(f"{'warn' if c.ok is None else 'ok  ' if c.ok else 'FAIL'} {c.what}: {c.detail}")
    return all(c.ok is not False for c in checks)


# ---------------------------------------------------------------- command line
def read_settings(args: list[str]) -> dict[str, list[float]]:
    """name=value or name=value,value,... for the settings of Hinge."""
    names = [f.name for f in fields(Hinge)]
    out: dict[str, list[float]] = {}
    for arg in args:
        name, _, values = arg.partition("=")
        if name not in names:
            raise SystemExit(f"unknown setting {name!r}; there are: {', '.join(names)}")
        try:
            out[name] = [float(v) for v in values.split(",")]
        except ValueError:
            raise SystemExit(f"{arg!r}: expected {name}=number") from None
    return out


def one_hinge(args: list[str]) -> Hinge:
    settings = read_settings(args)
    if several := [name for name, values in settings.items() if len(values) > 1]:
        raise SystemExit(f"several values for {several[0]}: use hinge_plate.py")
    return make({name: values[0] for name, values in settings.items()})


def make(settings: dict[str, float]) -> Hinge:
    try:
        return replace(Hinge(), **settings)
    except ValueError as problem:
        raise SystemExit(f"{settings}: {problem}") from None


def main() -> None:
    h = one_hinge(sys.argv[1:])
    name = "test" if h == Hinge() else "custom"
    OUT.mkdir(parents=True, exist_ok=True)
    export(h.bottom, OUT / f"{name}_bottom.stl")
    export(h.lid.rotate((180, 0, 0)), OUT / f"{name}_lid.stl")
    print(f"{OUT.relative_to(Path(__file__).parent).as_posix()}/{name}_bottom.stl and {name}_lid.stl")
    if not show(check(h)):
        raise SystemExit("some checks failed")


if __name__ == "__main__":
    main()
