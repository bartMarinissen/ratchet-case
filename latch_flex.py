"""Latch with ears that flex, for a much larger snap than "slot-less" (latch.py). For PETG.

  uv run latch_flex.py                  build and check the test pair
  uv run latch_flex.py slit_depth=20    the same with other settings

Two slits, seen on the front of the latch, cut its ends loose from the middle. Each end is
an ear on a leg that bends inward, along the axis. The slots in the ears get less deep
towards the hollows, so going on pushes each ear in by `flex`; at home it springs back.
That is the only snap: the flats on the cones pass the slots freely.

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
    length: float = 23
    flex: float = 0.8               # of each ear, at the axis, along it
    ramp: float = 4.0               # distance from home where the ears start to flex
    ear: float = 5.3                # thickness of ear and leg, along the axis
    slit_depth: float = 19          # from the axis down to the end of the slits
    flange: float = 2.0             # thickness of the lid's flanges, along the axis
    flange_gap: float = 0.15        # on each side of a flange
    flange_tip: float = 0.4         # radius
    dip: float = 1.2                # depth of the dip in the ear
    dip_gap: float = 0.3            # room around the flange in its dip; a flexing ear tilts
    flats_gap: float = 0.7          # slot wider than the flats, both sides together; a flexing ear tilts
    snap: Hinge = Hinge(slot_lean=0, insertion_angle=0, flats_overlap=0)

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
        return replace(self.snap, points_overlap=2 * overlap, points_travel=self.ramp, slot_share=share)

    @property
    def strain(self) -> float:
        """At the foot of the leg with the ear flexed; a plain beam, no notch effect."""
        return 1.5 * self.ear * self.flex / self.slit_depth ** 2

    @property
    def push(self) -> float:
        """N to flex one ear; the leg counts as thick as the plate over its whole height."""
        return MODULUS * self.plate * self.ear ** 3 / 4 * self.flex / self.slit_depth ** 3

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

    def slab(self, c: CrossSection, x0: float, x1: float) -> Manifold:
        return self.solid(c, (x1 - x0) / 2).translate(((x0 + x1) / 2, 0, 0))

    @cached_property
    def latch(self) -> Manifold:
        h, half = self.slots, self.width / 2 - self.snap.side_gap
        m = self.solid(self.profile, half)
        holes = turn(self.at_end(h.cone(h.hollow_r, h.cone_gap) + h.slot()), self.flat_tilt - self.insertion_angle)
        x1, r = self.x_in, self.slit / 2
        slit = box(x1 - 2 * r, x1, -20, 20, r - self.slit_depth, 20)
        slit += Manifold.cylinder(40, r, r, 48).rotate((90, 0, 0)).translate((x1 - r, 20, r - self.slit_depth))
        dip = self.slab(self.wedge(self.dip_gap), x1 - 0.01, x1 + self.dip)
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
        end = box(self.x_in - 0.001, 50, -20, 20, -self.slit_depth, 20)
        return self.latch ^ end, self.latch - end

    def bent(self, by: float) -> Manifold:
        """The +X ear, pushed in by this much at the axis. Right near the axis only: the end of
        a bent leg tilts as if it turned about a point a third of the way up from its foot."""
        x, z = self.x_in + self.ear / 2, -self.slit_depth * 2 / 3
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
    add("strain", l.strain < 0.025, f"{l.strain:.1%} at the foot of the leg, {l.push:.0f} N per ear")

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
