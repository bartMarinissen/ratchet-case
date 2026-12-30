"""How the latch attaches to the lid: the snap hinge turned inside out.

This is the version called "slot-less", locked: leave the defaults as they are.

  uv run latch.py                       build and check the test pair
  uv run latch.py insertion_angle=-30   the same with other settings

The latch lies in a recess in the front of the lid and is as wide as that recess. Fixed cones on the recess's side walls point inward, into hollows in the ends
of the latch. Their flats lean back by flat_tilt; the latch goes on along them, from the
front and below. The slots are in the latch, turned so that they line up with the flats at
insertion_angle. Below 0 that is swung inward, which only the open or loose lid allows.

Half a turn from insertion_angle the slots line up again, the other way round. The lid
above the recess stops the latch before that, at swing.

The snap is that of hinge_flats.py. How the latch holds the case shut is not designed
yet: its lower part is only a plain plate.

Frame as in hinge_shapes.py: origin on the axis, front of the case at y = -radius.
Angle 0 is the latch hanging down, closed; it swings out to the front.
"""
import sys
from dataclasses import dataclass, replace
from functools import cached_property
from pathlib import Path

import numpy as np
from manifold3d import CrossSection, Manifold

from hinge_behind import cut
from hinge_escape import escape, jaws
from hinge_flats import Check, Hinge, flats_blocked, overhang, points_blocked, show
from hinge_shapes import both, box, export, go, outline, turn

OUT = Path(__file__).parent / "case" / "latch_slot-less"


@dataclass(frozen=True)
class Latch:
    """Settings in mm and degrees."""
    width: float = 40               # of the recess; the latch fills it but for snap.side_gap
    insertion_angle: float = -45    # how far the latch is swung out to go on; negative: inward
    flat_tilt: float = 45           # the top of the cones' flats leans this far to the rear
    swing: float = 110              # its front then lies against the lid above the recess
    plate: float = 3.5              # thickness below the axis
    length: float = 14              # of the plate, below the axis
    edge: float = 60                # overhang of the flat along the top edge, printed on its front
    root: float = 45                # slope of the line from the knuckle to the plate's inner side
    lid_height: float = 12          # outside, above the parting plane
    axis_height: float = 4.25       # above the parting plane
    side_wall: float = 6            # test pair: lid beside the recess
    # Both upright: the latch is turned instead. The cones are as printed: those of the hinges have changed since.
    snap: Hinge = Hinge(slot_lean=0, insertion_angle=0, cone_angle=88, edge_width=0, edge_depth=0)

    def __post_init__(self) -> None:
        if not -90 <= self.insertion_angle <= self.swing:
            raise ValueError("insertion_angle must be between -90 and swing")

    @property
    def way_off(self) -> float:
        """Direction in which the latch comes off, as in go()."""
        return -90 - self.flat_tilt

    # ------------------------------------------------ outlines, in the YZ plane
    @property
    def corner(self) -> tuple[float, float]:
        """Where the flat along the latch's top edge meets its front; just outside the circle."""
        r = self.snap.radius
        return -r, r * float(np.tan(np.radians(90 - self.edge) / 2))

    @cached_property
    def profile(self) -> CrossSection:
        """Of the closed latch: a circle, its front face tangent to it, a flat along the
        top edge so that it prints on its front, and at the back a tangent line to the plate."""
        r, a = self.snap.radius, np.radians(self.root)
        inner = self.plate - r
        # Where the tangent touching the circle at -root degrees meets the plate's inner side.
        z = -(r - inner * float(np.cos(a))) / float(np.sin(a))
        neck = CrossSection.batch_hull([CrossSection.circle(r, 180), CrossSection([[(-r, z), (inner, z), self.corner]])])
        return neck + CrossSection.square((self.plate, self.length)).translate((-r, -self.length))

    @cached_property
    def pocket(self) -> CrossSection:
        """Recess: a circle that clears the latch's corner; tangent to it the stop above, against which
        the latch's front lies at swing, and the back, straight down."""
        r, far = float(np.hypot(*self.corner)) + self.snap.radial_gap, 60.0
        a = np.radians(180 - self.swing)
        y, z = r * float(np.cos(a)), r * float(np.sin(a))
        room = outline([(y, z), (y - far * float(np.sin(a)), z + far * float(np.cos(a))), (-far, -far), (r, -far), (r, 0)])
        return room + CrossSection.circle(r, 180)

    # ------------------------------------------------ parts
    def at_end(self, m: Manifold) -> Manifold:
        """From the hinge's +X end to this one: the cones point the other way."""
        return m.mirror((1, 0, 0)).translate((self.width / 2 + self.snap.x_knuckle, 0, 0))

    @staticmethod
    def solid(c: CrossSection, half: float) -> Manifold:
        return c.extrude(2 * half).rotate((90, 0, 90)).translate((-half, 0, 0))

    @cached_property
    def cones(self) -> Manifold:
        return turn(both(self.at_end(self.snap.cones.trim_by_plane((1, 0, 0), 0))), self.flat_tilt)

    @cached_property
    def latch(self) -> Manifold:
        """Closed, in place."""
        h = self.snap
        holes = self.at_end(h.cone(h.hollow_r, h.cone_gap) + h.slot())
        return self.solid(self.profile, self.width / 2 - h.side_gap) - both(turn(holes, self.flat_tilt - self.insertion_angle))

    @cached_property
    def block(self) -> Manifold:
        w, r = self.width / 2 + self.side_wall, self.snap.radius
        return box(-w, w, -r, r + 6, -self.axis_height, self.lid_height - self.axis_height)

    @cached_property
    def shell(self) -> Manifold:
        """The lid without its cones."""
        return self.block - self.solid(self.pocket, self.width / 2)

    @cached_property
    def lid(self) -> Manifold:
        return self.shell + self.cones


# ---------------------------------------------------------------- measures
def hold(l: Latch, angle: float) -> float:
    """hinge_escape.py's measure: how far a slot must open to let the cone out, in mm.

    Seen from the latch, with its slot up. The bottom of the case is left out; closed, it
    blocks the way as well."""
    h, x = l.snap, l.width / 2 - l.snap.side_gap - 0.03
    upright = l.insertion_angle - l.flat_tilt
    lid = cut(turn(l.lid, upright - angle), x)
    latch = cut(turn(l.latch, upright), x).simplify(0.006)
    return escape((lid ^ CrossSection.circle(h.hollow_r + 0.02, 180)).simplify(0.006),
                  (lid - CrossSection.circle(h.radius + 0.4, 180)).simplify(0.006),
                  latch + CrossSection.circle(h.radius, 180),
                  jaws(latch ^ CrossSection.circle(h.radius + 0.01, 180), 90))


def lip(l: Latch) -> float:
    """Height of the lid's front edge above the recess, which stops the latch."""
    front = l.pocket ^ CrossSection.square((0.01, 40)).translate((-l.snap.radius, 0))
    return l.lid_height - l.axis_height - float(front.bounds()[3])


def check(l: Latch) -> list[Check]:
    out: list[Check] = []
    for name, m in (("lid", l.lid), ("latch", l.latch)):
        out.append(Check(f"{name} is one solid", len(m.decompose()) == 1, f"{m.volume() / 1000:.1f} cm3"))
    hit, at = max(((turn(l.latch, a) ^ l.lid).volume(), a) for a in np.arange(min(0.0, l.insertion_angle), l.swing + 0.5, 1.0))
    out.append(Check(f"swings freely, {min(0.0, l.insertion_angle):g} to {l.swing:g} deg", hit < 0.05, f"worst overlap {hit:.3f} mm3 at {at:.0f} deg"))
    hit = (turn(l.latch, l.swing + 6) ^ l.lid).volume()
    out.append(Check(f"stops past {l.swing:g} deg", True if hit > 1 else None, f"overlap {hit:.0f} mm3 six degrees further"))
    there = turn(l.latch, l.insertion_angle)
    hit = max((go(there, float(d), l.way_off) ^ l.shell).volume() for d in np.arange(0, 16, 0.5))
    out.append(Check(f"body clear going on at {l.insertion_angle:g} deg", hit < 0.05, f"{hit:.2f} mm3 in the way"))
    # The snap itself, both on the plain hinge and as an overlap of these parts.
    h, path = l.snap, (0.1, 0.2, 0.4, 0.7, 1.0, 2.0, 3.0)
    flats = max(flats_blocked(h, 0, d) for d in path)
    points = max(points_blocked(h, d) for d in path)
    out.append(Check("snap as in the hinge", abs(flats - h.flats_overlap) < 0.03 and abs(points - h.points_overlap) < 0.02,
                     f"flats {flats:.2f}, points {points:.2f} mm"))
    on = [(go(there, d, l.way_off) ^ l.lid).volume() for d in (0.0, 0.3, 9.0)]
    out.append(Check("squeezes just before home, not at home", on[0] < 0.05 and on[1] > 0.1 and on[2] < 0.05,
                     ", ".join(f"{v:.2f}" for v in on) + " mm3 at 0, 0.3 and 9 mm from home"))
    out.append(Check("stop is thick enough", lip(l) >= 1.5, f"front edge of the lid above the latch: {lip(l):.1f} mm"))
    steep = overhang(l.lid.rotate((180, 0, 0)))
    out.append(Check("lid prints without support", steep < 0.1, f"{steep:.2f} mm2 leans more than 46 deg, upside down"))
    # Lying on its front: -y becomes down.
    steep = overhang(l.latch.rotate((90, 0, 0)), max(45, l.edge) + 1)
    out.append(Check("latch prints without support", steep < 0.1,
                     f"{steep:.2f} mm2 leans more than the {l.edge:g} deg of its top edge, on its front"))
    return out


def main() -> None:
    settings: dict[str, float] = {}
    for arg in sys.argv[1:]:
        name, _, value = arg.partition("=")
        if name not in Latch.__dataclass_fields__ or name == "snap":
            raise SystemExit(f"unknown setting {name!r}; there are: {', '.join(Latch.__dataclass_fields__)}")
        settings[name] = float(value)
    l = replace(Latch(), **settings)    # type: ignore[arg-type]
    name = "custom" if settings else "test"
    OUT.mkdir(parents=True, exist_ok=True)
    export(l.lid.rotate((180, 0, 0)), OUT / f"{name}_lid.stl")
    export(l.latch.rotate((90, 0, 0)), OUT / f"{name}_latch.stl")
    if not show(check(l)):
        raise SystemExit("some checks failed")


if __name__ == "__main__":
    main()
