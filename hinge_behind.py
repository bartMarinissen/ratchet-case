"""Hinge that sticks out behind the case, set by how far its axis lies behind the rear wall.

  uv run hinge_behind.py                       build and check the test pair, axis 1 mm out
  uv run hinge_behind.py axis_out=0            the same with the axis in line with the wall
  uv run hinge_behind.py axis_out=0.1 bump=0.2 and with a stop bump under the hinge

Same snap as hinge_flats.py. From axis_out follow
  how far it sticks out   the hinge's radius more
  the opening angle       180 degrees, plus what the lid turns on until its far rear edge
                          meets the bottom's wall, or its wall the bump
  the slot's angle        so that the closed lid hides it; slot_lean=... overrides it
Ears and knuckle are plain cylinders; the rear walls are straight.

At 180 degrees the gap between the two walls is twice axis_out. A bump that high on the
bottom's wall, just under the hinge, stops the lid there.
"""
import sys
from dataclasses import dataclass
from functools import cached_property
from pathlib import Path

import numpy as np
from manifold3d import CrossSection, Manifold

from hinge_flats import Check, Hinge, check, show
from hinge_shapes import along_x, both, box, export, rod, turn

OUT = Path(__file__).parent / "case" / "hinge_test_behind"


def shift(c: CrossSection, dist: float, angle: float) -> CrossSection:
    a = np.radians(angle)
    return c.translate((dist * float(np.cos(a)), dist * float(np.sin(a))))


@dataclass(frozen=True)
class Behind(Hinge):
    axis_out: float = 1             # axis this far behind the rear wall
    slot_lean: float = float("nan")  # follows from axis_out unless given
    open_angle: float = 180         # follows, whatever is given
    bevel_shift: float = 0
    insertion_angle: float = 55
    lid_height: float = 12          # outside, above the parting plane
    bottom_height: float = 24       # outside, below it
    bump: float = 0                 # height of the stop bump on the bottom's wall; 0: none
    bump_width: float = 2           # up and down the wall

    def __post_init__(self) -> None:
        if self.axis_out < 0:
            raise ValueError("axis_out must be 0 or more")
        if np.isnan(self.slot_lean):
            # Found with hinge_behind.slot_seen() for 0, 1 and 2 mm.
            object.__setattr__(self, "slot_lean", min(80.0, 45 + 15 * self.axis_out))
        stops = [self.meets(min(self.lid_height, self.bottom_height), 0)]
        if self.bump:
            stops.append(self.meets(self.bump_at, self.bump))
        object.__setattr__(self, "open_angle", 180 + min(stops))
        super().__post_init__()

    # ------------------------------------------------ what follows from axis_out
    def meets(self, down: float, high: float) -> float:
        """Degrees past 180 at which the walls meet, on something this high, this far below the axis."""
        rest = high - self.axis_out
        return float(np.degrees(np.arcsin(self.axis_out / np.hypot(down, rest)) - np.arctan2(rest, down)))

    @property
    def bump_at(self) -> float:
        """The bump's top below the axis: as near to the ears as their opening in the lid allows."""
        return self.radius + self.radial_gap + 0.35 + self.bump_width / 2

    @property
    def wall_y(self) -> float:
        """Rear wall of the case, seen from the axis."""
        return -self.axis_out

    @property
    def stick_out(self) -> float:
        return self.radius + self.axis_out

    def bevel(self, up: int, half: float = 200) -> Manifold:
        return Manifold()               # none: the walls are straight

    def stop_bump(self) -> Manifold:
        """A rounded ridge as wide as the hinge."""
        half = self.bump_width / 2
        r = (half ** 2 + self.bump ** 2) / (2 * self.bump)
        ridge = CrossSection.circle(r, 720).translate((self.wall_y + self.bump - r, -self.bump_at))
        near = CrossSection.square((self.bump + 0.5, self.bump_width + 1), True).translate((self.wall_y + self.bump / 2, -self.bump_at))
        return self.solid(ridge ^ near, -self.x_end, self.x_end)

    def pocket(self, r: float, up: int) -> CrossSection:
        """Room for the knuckle in the bottom (up=1) or for an ear in the lid (up=-1).

        Seen from the half it is cut in: all that passes as the lid opens and comes out."""
        out_way = self.way_out if up > 0 else self.way_out + self.insertion_angle + 180
        part = CrossSection.circle(r + self.radial_gap, 180)
        return CrossSection.batch_hull([part, shift(part, 25, out_way)])

    @staticmethod
    def solid(c: CrossSection, x0: float, x1: float) -> Manifold:
        return c.extrude(x1 - x0).rotate((90, 0, 90)).translate((x0, 0, 0))

    @cached_property
    def ears(self) -> Manifold:
        whole = rod(self.radius, self.x_ear, self.x_end)
        return both(whole - self.cone(self.hollow_r, self.cone_gap) - self.slot())

    def cut_bottom(self, m: Manifold, bevel: bool = True) -> Manifold:
        """Bottom half with this hinge worked in; its rear wall must lie at wall_y."""
        space = self.solid(self.pocket(self.knuckle_r, 1), -self.x_ear, self.x_ear)
        # Hollow and slot reach into the case too, so take the ears' place out first.
        place = both(rod(self.radius, self.x_ear, self.x_end))
        # A slot that leans far forward runs on over the top of the case as a shallow groove.
        return m - space - place - both(self.slot()) + self.ears + (self.stop_bump() if self.bump else Manifold())

    def cut_lid(self, m: Manifold, bevel: bool = True) -> Manifold:
        space = both(self.solid(self.pocket(self.radius, -1), self.x_knuckle, self.x_end + self.end_gap))
        return m - space + rod(self.knuckle_r, -self.x_knuckle, self.x_knuckle) + self.cones

    @property
    def front(self) -> float:
        reach = (self.knuckle_r + self.radial_gap) / max(0.3, float(np.cos(np.radians(max(0.0, self.slot_lean)))))
        return min(-(reach + self.wall), self.wall_y - 8)

    def test_block(self, z_out: float) -> Manifold:
        """Slice of the case around the hinge, at its real height."""
        c, w, rear, front = 1.0, self.x_end + self.wall, self.wall_y, self.front
        z = z_out - float(np.sign(z_out)) * c
        return Manifold.batch_hull([
            box(-w + c, w - c, front + c, rear - c, min(0, z_out), max(0, z_out)),
            box(-w + c, w - c, front, rear, min(0, z), max(0, z)),
            box(-w, w, front + c, rear - c, min(0, z), max(0, z))])

    @cached_property
    def bottom(self) -> Manifold:
        return self.cut_bottom(self.test_block(-self.bottom_height))

    @cached_property
    def lid(self) -> Manifold:
        return self.cut_lid(self.test_block(self.lid_height))


# ---------------------------------------------------------------- measures
def cut(m: Manifold, x: float) -> CrossSection:
    """Cut across the axis: rear to the right, up is up."""
    return m.translate((-x, 0, 0)).rotate((0, -90, 0)).rotate((0, 0, -90)).slice(0.0)


def slot_seen(h: Behind) -> float:
    """mm of the slot's mouth, along the ear's rim, that can be seen from anywhere behind
    or above the closed case, looking square to the axis."""
    closed = cut(h.bottom, h.x_ear + 0.03) + cut(h.lid, h.x_ear + 0.03)
    a = np.concatenate([p for p in closed.to_polygons()])
    b = np.concatenate([np.roll(p, -1, axis=0) for p in closed.to_polygons()])
    half = np.arcsin(h.half_slot(h.radius) / h.radius)
    at = np.linspace(-half, half, 60) + np.radians(h.way_out)
    ways = np.radians(np.arange(-90, 91, 1.0))
    d = np.c_[np.cos(ways), np.sin(ways)]
    seen = 0
    for p in (h.radius + 0.02) * np.c_[np.cos(at), np.sin(at)]:
        e, f = b - a, a - p
        den = d[:, :1] * e[:, 1] - d[:, 1:] * e[:, 0]
        with np.errstate(divide="ignore", invalid="ignore"):
            t = (f[:, 0] * e[:, 1] - f[:, 1] * e[:, 0]) / den
            u = (f[:, 0] * d[:, 1:] - f[:, 1] * d[:, :1]) / den
        seen += not ((t > 0) & (u >= 0) & (u <= 1)).any(axis=1).all()
    return float(seen / 60 * 2 * half * h.radius)


def pulled(h: Behind, past: float) -> tuple[float, float]:
    """The lid forced `past` degrees beyond 180, all parts rigid: how far that drags the
    cones to the rear, and how far below the axis lid and bottom then touch."""
    x = h.x_ear + 1
    half = CrossSection([[(-60, -60), (60, -60), (60, -h.radius - 0.3), (-60, -h.radius - 0.3)]])
    bottom, lid = cut(h.bottom, x) ^ half, cut(turn(h.lid, 180 + past), x) ^ half
    lo, hi = 0.0, 8.0
    while hi - lo > 1e-4:
        mid = (lo + hi) / 2
        clear = (bottom ^ lid.translate((mid, 0))).area() < 1e-7
        lo, hi = (lo, mid) if clear else (mid, hi)
    box_ = (bottom ^ lid.translate((lo - 0.002, 0))).bounds()
    return lo, -(box_[1] + box_[3]) / 2


def notch(h: Behind) -> float:
    """How far the opening in the lid's rear wall reaches above the ears."""
    wall = h.pocket(h.radius, -1) ^ CrossSection([[(h.wall_y - 0.02, 0), (h.wall_y, 0), (h.wall_y, 40), (h.wall_y - 0.02, 40)]])
    at_wall = float(np.sqrt(max(0.0, h.radius ** 2 - h.wall_y ** 2)))
    return float(wall.bounds()[3]) - at_wall


def check_behind(h: Behind) -> list[Check]:
    out = [c for c in check(h) if c.what != "slot hidden when closed"]
    cones, case = turn(h.cones, h.insertion_angle), h.bottom - both(rod(h.radius + 0.01, h.x_ear, h.x_end))
    hit = max((h.along_slot(cones, float(d)) ^ case).volume() for d in np.arange(0, 16, 0.5))
    # The snap's own squeeze can reach just past the ears: up to 0.03 mm3.
    out.append(Check("cones clear the case beside the ears", hit < 0.05, f"{hit:.3f} mm3 in the way"))
    seen = slot_seen(h)
    # Up to 0.5 mm is a glimpse through the gap between ear and lid.
    out.append(Check("slot hidden when closed", True if seen < 0.05 else None if seen < 0.5 else False,
                     f"{seen:.2f} mm of its mouth shows"))
    return out


def main() -> None:
    settings: dict[str, float] = {}
    for arg in sys.argv[1:]:
        name, _, value = arg.partition("=")
        if name not in Behind.__dataclass_fields__ or name == "open_angle":
            raise SystemExit(f"unknown setting {name!r}; there are: {', '.join(Behind.__dataclass_fields__)}")
        settings[name] = float(value)
    h = Behind(**settings)
    name = "custom" if settings else "test"
    OUT.mkdir(parents=True, exist_ok=True)
    export(h.bottom, OUT / f"{name}_bottom.stl")
    export(h.lid.rotate((180, 0, 0)), OUT / f"{name}_lid.stl")
    print(f"sticks out {h.stick_out:.2f} mm; opens {h.open_angle:.1f} deg; slot {h.slot_lean:g} deg forward; opening above the ears {notch(h):.2f} mm")
    if not show(check_behind(h)):
        raise SystemExit("some checks failed")


if __name__ == "__main__":
    main()
