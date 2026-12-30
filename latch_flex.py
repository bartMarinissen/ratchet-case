"""Latch with ears that flex, for a much larger snap than "slot-less" (latch.py). For PETG.

  uv run latch_flex.py                  build and check the test pair
  uv run latch_flex.py slit_depth=20    the same with other settings

Two slits, seen on the front of the latch, cut its ends loose from the middle. Each end is
an ear on a leg that bends inward, along the axis. The slots in the ears get less deep
towards the hollows, so going on pushes each ear in by `flex`; at home it springs back.
That is the only snap: the flats on the cones pass the slots freely.

The slits jog outward below the ear. So the ear is thick, for the hollow and the dip, and the
leg below it thin enough to bend. The legs also carry the whole pull that keeps the case shut.

A flange on the lid sits in each slit, between ear and middle, and keeps it from closing.
It is a wedge that points at the axis from the rear top corner of the recess, the way the
latch goes on. At insertion_angle it lies over a dip of the same shape in the ear, so there
the ear can flex. Its angle is the turn from there to closed: then the wedge has just left
its dip, and all of it faces solid ear. A wider one would only face its own dip.
"""
import sys
from dataclasses import dataclass, replace
from functools import cached_property
from pathlib import Path

import numpy as np
from manifold3d import CrossSection, Manifold

from hinge_behind import cut
from hinge_flats import Check, Hinge, overhang, show, smallest
from hinge_shapes import both, box, export, go, turn
from latch import Latch, lip

OUT = Path(__file__).parent / "case" / "latch_flex"
MODULUS = 2000.0        # MPa, printed PETG, roughly


@dataclass(frozen=True)
class FlexLatch(Latch):
    """Settings in mm and degrees, besides those of Latch."""
    axis_height: float = 3.0        # as low as the cones allow without hanging below the lid
    plate: float = 4.7              # as thick as passes the lid's lower corner going on
    length: float = 23
    flex: float = 0.8               # of each ear, at the axis, along it
    ramp: float = 4.0               # distance from home where the ears start to flex
    ear: float = 6.0                # thickness of the ear, along the axis
    leg: float = 4.5                # and of the leg below it
    jog_from: float = 3.5           # the slits jog outward from this far below the axis
    jog_angle: float = 30           # from straight down
    slit_depth: float = 19          # from the axis down to the end of the slits
    flange: float = 2.0             # thickness of the lid's flanges, along the axis
    flange_gap: float = 0.15        # on each side of a flange
    flange_tip: float = 0.4         # radius
    dip: float = 1.2                # depth of the dip in the ear
    dip_gap: float = 0.3            # room around the flange in its dip; a flexing ear tilts
    flats_gap: float = 0.9          # slot wider than the flats, both sides together; a flexing ear tilts
    # The cones are as printed: those of the hinges have changed since.
    snap: Hinge = Hinge(slot_lean=0, insertion_angle=0, flats_overlap=0, cone_angle=89, edge_width=0, edge_depth=0)

    # ------------------------------------------------ sizes that follow
    @property
    def slit(self) -> float:
        return self.flange + 2 * self.flange_gap

    @property
    def x_in(self) -> float:
        """Inner face of the ear."""
        return self.width / 2 - self.snap.side_gap - self.ear

    @cached_property
    def slots(self) -> Hinge:
        """The hinge whose slots the ears get."""
        # The ear lets go where the ramp meets the hollow's 45 degree side, `flex` before home.
        crest = 1.1 * self.flex     # the tilt of the flexing ear takes about a tenth off
        overlap = crest / (1 - crest / self.ramp)
        share = self.snap.slot_share + self.flats_gap / 2 / self.snap.hollow_r
        return replace(self.snap, points_overlap=2 * overlap, points_travel_share=self.ramp / self.snap.radius, slot_share=share)

    @cached_property
    def bending(self) -> tuple[float, float, float]:
        """Of the ear and leg as a beam, for 1 N on the ear at the axis: how far it moves, how
        much it tilts, and the largest strain. No notch effect."""
        down = (np.arange(400) + 0.5) * self.slit_depth / 400
        step = self.slit_depth / 400
        slope = float(np.tan(np.radians(self.jog_angle)))
        thick = np.clip(self.ear - (down - self.jog_from) * slope, self.leg, self.ear)
        wide = np.array([(self.profile ^ CrossSection.square((40, 0.01)).translate((-20, -z))).area() / 0.01 for z in down])
        curve = down / (MODULUS * wide * thick ** 3 / 12)
        return float((curve * down).sum() * step), float(curve.sum() * step), float((curve * thick / 2).max())

    @property
    def strain(self) -> float:
        """The largest, with the ear flexed."""
        return self.flex * self.bending[2] / self.bending[0]

    @property
    def push(self) -> float:
        """N to flex one ear."""
        return self.flex / self.bending[0]

    def pull(self, force: float) -> float:
        """MPa in the legs when the case is pulled open with this many N. The legs lie in front
        of the axis, so the pull bends them too; it is taken to act in line with the axis."""
        off = self.snap.radius - self.plate / 2
        return force / 2 / (self.leg * self.plate) * (1 + 6 * off / self.plate)

    @cached_property
    def slit_outline(self) -> CrossSection:
        """Of the +X slit, seen from the front: x and z. The same width all along."""
        r, x = self.slit / 2, self.x_in - self.slit / 2
        a, out = np.radians(self.jog_angle), self.ear - self.leg
        # Ear and leg must keep their thickness, so the bends of the middle line shift a bit.
        shift = r * float(np.tan(a / 2))
        z = -self.jog_from - shift
        line = [(x, 20.0), (x, z), (x + out, z - out / float(np.tan(a))), (x + out, r - self.slit_depth)]
        dots = [CrossSection.circle(r, 64).translate(p) for p in line]
        path = CrossSection()
        for one, two in zip(dots, dots[1:]):
            path += CrossSection.batch_hull([one, two])
        return path.offset(0.8, quality=64).offset(-0.8, quality=64)     # rounds the inner corners

    # ------------------------------------------------ parts
    def wedge(self, grow: float = 0.0) -> CrossSection:
        """The flange, seen from the latch at insertion_angle: it points level to the front."""
        half, far = np.radians(-self.insertion_angle / 2), 30.0
        tip = CrossSection.circle(self.flange_tip, 64).translate((self.flange_tip / float(np.sin(half)), 0))
        rear = CrossSection.square((0.01, 2 * far * float(np.tan(half))), True).translate((far, 0))
        return CrossSection.batch_hull([tip, rear]).offset(grow, quality=64)

    def blocking(self, angle: float) -> float:
        """mm2 of flange that faces ear, not dip, with the latch at this angle."""
        flange = cut(self.flanges, self.x_in - self.flange_gap - self.flange / 2)
        ear = (self.profile - self.wedge(self.dip_gap)).rotate(-angle)
        return float((flange ^ ear).area())

    @cached_property
    def pocket(self) -> CrossSection:
        """As in Latch, with the lower rear corner bevelled where a thick plate needs the room."""
        room = super().pocket
        plate = CrossSection.square((60, 60)).translate((self.plate - self.snap.radius + self.snap.radial_gap - 60, -60))
        return room + plate.rotate(-self.insertion_angle)

    @property
    def bevel(self) -> float:
        """How far that bevel reaches to the rear and up, in mm; 0 if there is none."""
        def back(z: float) -> float:
            line = self.pocket ^ CrossSection.square((80, 0.001)).translate((-60, z))
            return float(line.bounds()[2])
        return max(0.0, back(0.001 - self.axis_height) - back(-0.001))

    def slab(self, c: CrossSection, x0: float, x1: float) -> Manifold:
        return self.solid(c, (x1 - x0) / 2).translate(((x0 + x1) / 2, 0, 0))

    @cached_property
    def latch(self) -> Manifold:
        return self.slitted

    @cached_property
    def slitted(self) -> Manifold:
        """The latch of this version, also for those that build on it."""
        h, half = self.slots, self.width / 2 - self.snap.side_gap
        m = self.solid(self.profile, half)
        holes = turn(self.at_end(h.cone(h.hollow_r, h.cone_gap) + h.slot()), self.flat_tilt - self.insertion_angle)
        slit = self.slit_outline.extrude(40).rotate((90, 0, 0)).translate((0, 20, 0))
        dip = self.slab(self.wedge(self.dip_gap), self.x_in - 0.01, self.x_in + self.dip)
        return m - both(holes + slit + dip)

    @cached_property
    def flanges(self) -> Manifold:
        x = self.x_in - self.flange_gap
        flange = turn(self.slab(self.wedge(), x - self.flange, x), self.insertion_angle)
        return both(flange ^ self.block)

    @cached_property
    def shell(self) -> Manifold:
        return self.block - self.solid(self.pocket, self.width / 2) + self.flanges

    # ------------------------------------------------ bending
    @cached_property
    def pieces(self) -> tuple[Manifold, Manifold]:
        """The +X ear with its leg, and the rest."""
        loose = self.latch.trim_by_plane((0, 0, 1), self.slit / 2 - self.slit_depth).decompose()
        ear = max(loose, key=lambda m: m.bounding_box()[3])
        return ear, self.latch - ear

    def bent(self, by: float) -> Manifold:
        """The +X ear, pushed in by this much at the axis. Right near the axis only: it turns
        about the point that gives it the tilt of the bent leg."""
        x, z = self.x_in + self.ear / 2, -self.bending[0] / self.bending[1]
        angle = float(np.degrees(np.arctan(by / -z)))
        return self.pieces[0].translate((-x, 0, -z)).rotate((0, -angle, 0)).translate((x, 0, z))

    def needs(self, dist: float, wider: float = 0.0) -> float:
        """How far the ear has to flex, this far from home; also for cones wider across their flats."""
        share = self.snap.slot_share + wider / 2 / self.snap.hollow_r
        cones = self.cones if wider == 0 else replace(self, snap=replace(self.snap, slot_share=share)).cones
        cones = go(turn(cones, -self.insertion_angle), dist, self.way_off + 180 + self.insertion_angle)
        return smallest(lambda s: bool((self.bent(s) ^ cones).volume() < 2e-3), 3.0)

    def allows(self, angle: float, dist: float = 0.0) -> float:
        """How far the ear can flex before a flange or the middle of the latch stops it."""
        flanges = go(turn(self.flanges, -angle), dist, self.way_off + 180 + angle)
        stop = self.pieces[1].trim_by_plane((0, 0, 1), -self.slit_depth / 2) + flanges
        free, most = 0.0, 2.0
        while most - free > 0.01:
            mid = (free + most) / 2
            free, most = (mid, most) if (self.bent(mid) ^ stop).volume() < 2e-3 else (free, mid)
        return free


def check(l: FlexLatch) -> list[Check]:
    out: list[Check] = []

    def add(what: str, ok: object, detail: str) -> None:
        out.append(Check(what, bool(ok), detail))

    for name, m in (("lid", l.lid), ("latch", l.latch)):
        add(f"{name} is one solid", len(m.decompose()) == 1, f"{m.volume() / 1000:.1f} cm3")
    hit, at = max(((turn(l.latch, a) ^ l.lid).volume(), a) for a in np.arange(l.insertion_angle, l.swing + 0.5, 2.5))
    add(f"swings freely, {l.insertion_angle:g} to {l.swing:g} deg", hit < 0.05, f"worst overlap {hit:.3f} mm3 at {at:.0f} deg")
    hit = (turn(l.latch, l.swing + 8) ^ l.lid).volume()
    add(f"stops past {l.swing:g} deg", hit > 1, f"overlap {hit:.0f} mm3 eight degrees further")
    there = turn(l.latch, l.insertion_angle)
    hit = max((go(there, float(d), l.way_off) ^ l.shell).volume() for d in np.arange(0, 16, 0.5))
    add("body and flanges clear going on", hit < 0.05, f"{hit:.2f} mm3 in the way")

    path = (0.0, 0.2, 0.4, 0.6, 0.7, 0.8, 0.9, 1.0, 1.5, 2.0, 3.0, 4.0, 5.0)
    need, room = [l.needs(d) for d in path], [l.allows(l.insertion_angle, d) for d in path]
    add("snap", abs(max(need) - l.flex) < 0.08 and need[0] < 0.02,
        "flex " + ", ".join(f"{n:.2f} at {d:g}" for d, n in zip(path, need)) + " mm from home")
    spare = 0.0
    while spare < 0.6 and all(l.needs(d, spare + 0.05) < n + 0.03 for d, n in zip(path, need)):
        spare += 0.05
    add("no snap from the flats", spare >= 0.2, f"at least {spare:.2f} mm of room left, both sides together, with the ear flexed")
    add("room to flex going on", min(r - n for r, n in zip(room, need)) > 0.05, f"{min(room):.2f} mm")
    held = {a: l.allows(a) for a in (-30, -15, 0, 15, 30, 60, 90, l.swing)}
    add("ears blocked from closed on", max(v for a, v in held.items() if a >= 0) < 0.3,
        ", ".join(f"{v:.2f} at {a:g}" for a, v in held.items()) + " deg")
    add("blocked over a large area", l.blocking(0) > 4.5,
        ", ".join(f"{l.blocking(a):.1f} at {a:g}" for a in (0, 15, 30, 60, 90, l.swing)) + " deg, mm2 per ear")
    web = l.ear - l.dip - l.snap.depth
    add("ear thick enough behind the dip", web >= 0.99, f"{web:.2f} mm left at the hollow")
    low = l.axis_height + l.cones.trim_by_plane((-1, 0, 0), -l.width / 2).trim_by_plane((1, 0, 0), -l.width / 2).bounding_box()[2]
    add("cones end above the lid's edge", low > 0, f"by {low:.2f} mm")
    add("lid's lower corner stays whole", l.bevel < 0.01, f"bevel of {l.bevel:.2f} mm")
    add("strain", l.strain < 0.025, f"{l.strain:.1%} at most, {l.push:.0f} N per ear")
    add("legs strong enough", l.pull(100) < 20, f"{l.leg * l.plate:.1f} mm2 each, {l.pull(100):.0f} MPa at 100 N on the case")

    add("stop is thick enough", lip(l) >= 1.5, f"front edge of the lid above the latch: {lip(l):.1f} mm")
    steep = overhang(l.lid.rotate((180, 0, 0)))
    add("lid prints without support", steep < 0.1, f"{steep:.2f} mm2 leans more than 46 deg, upside down")
    steep = overhang(l.latch.rotate((90, 0, 0)), l.edge + 1)
    add("latch prints without support", steep < 0.1, f"{steep:.2f} mm2 leans more than {l.edge:g} deg, on its front")
    return out


def main() -> None:
    settings: dict[str, float] = {}
    for arg in sys.argv[1:]:
        name, _, value = arg.partition("=")
        if name not in FlexLatch.__dataclass_fields__ or name == "snap":
            raise SystemExit(f"unknown setting {name!r}; there are: {', '.join(FlexLatch.__dataclass_fields__)}")
        settings[name] = float(value)
    l = replace(FlexLatch(), **settings)    # type: ignore[arg-type]
    name = "custom" if settings else "test"
    OUT.mkdir(parents=True, exist_ok=True)
    export(l.lid.rotate((180, 0, 0)), OUT / f"{name}_lid.stl")
    export(l.latch.rotate((90, 0, 0)), OUT / f"{name}_latch.stl")
    if not show(check(l)):
        raise SystemExit("some checks failed")


if __name__ == "__main__":
    main()
