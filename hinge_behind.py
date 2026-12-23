"""Hinge that sticks out behind the case, by as little as the opening angle allows.

  uv run hinge_behind.py                              build and check the test pair
  uv run hinge_behind.py open_angle=200 lid_height=20 the same with other settings

Same snap as hinge_flats.py. What is new is where the axis lies. `wall_y` is the case's
rear wall, seen from the axis:
  up to 180 deg   the rear edges are bevelled, as in the flush hinge. The bevels may take
                  bevel_share of the height of lid and bottom, which limits how deep the
                  axis can lie; a hinge that fits under them entirely is flush.
  180 deg         no bevels; the axis lies in the rear wall. The rear walls meet, flat.
  over 180 deg    lean_walls=1: the bottom's rear wall leans inward, by what goes past 180
                  less lid_lean. The axis stays in line with the lid's straight wall.
                  lean_walls=0: straight walls. The axis lies behind them, or the lower of
                  lid and bottom would hit the other's wall.

Ears and knuckle are plain cylinders. Where they leave the wall their undersides, as
printed, would start out level; from 180 deg a tangent at `chin` degrees from vertical
replaces that part.
"""
import sys
from collections.abc import Iterable
from dataclasses import dataclass, replace
from functools import cached_property
from pathlib import Path

import numpy as np
from manifold3d import CrossSection, Manifold

from hinge_flats import Check, Hinge, check, show
from hinge_shapes import along_x, both, box, export, outline, rod

OUT = Path(__file__).parent / "case" / "hinge_test_behind"


def shift(c: CrossSection, dist: float, angle: float) -> CrossSection:
    a = np.radians(angle)
    return c.translate((dist * float(np.cos(a)), dist * float(np.sin(a))))


def swept(c: CrossSection, angles: Iterable[float]) -> CrossSection:
    """Everything a convex outline passes through while it turns about the axis."""
    steps = [c.rotate(float(a)) for a in angles]
    out = steps[0]
    for one, two in zip(steps, steps[1:]):
        out += CrossSection.batch_hull([one, two])
    return out


@dataclass(frozen=True)
class Behind(Hinge):
    open_angle: float = 180
    bevel_shift: float = 0
    insertion_angle: float = 55
    slot_lean: float = 45
    lid_height: float = 13.6        # outside, above the parting plane
    bottom_height: float = 13.6     # outside, below it
    bevel_share: float = 0.5        # of those heights that a bevel may take
    lean_walls: float = 1           # over 180 degrees: 1 leans the bottom's rear wall, 0 moves the axis back
    lid_lean: float = 0             # degrees of that lean given to the lid; uncovers the slot
    chin: float = 80                # overhang where ears and knuckle leave the wall

    # ------------------------------------------------ where the axis lies
    @property
    def bevels(self) -> tuple[float, float]:
        """Angles of the bevels of lid and bottom; none from 180 degrees."""
        return (self.lid_bevel, self.open_angle - self.lid_bevel) if self.open_angle < 180 else (0.0, 0.0)

    def wall_lean(self, up: int) -> float:
        """Degrees the rear wall of the lid (up=1) or bottom (up=-1) leans inward."""
        if self.open_angle <= 180 or not self.lean_walls:
            return 0.0
        return self.lid_lean if up > 0 else self.open_angle - 180 - self.lid_lean

    def chin_of(self, up: int) -> float:
        """The tangent runs on to a leaning wall. Level there, or the lid needs a larger opening."""
        return 90.0 if self.wall_lean(up) else self.chin

    def outside(self, up: int) -> CrossSection:
        """Everything behind the rear wall of the lid (up=1) or the bottom (up=-1)."""
        far, y = 50.0, self.wall_y
        slope = far * float(np.tan(np.radians(self.wall_lean(up))))
        high, low = (y - slope if up > 0 else y), (y - slope if up < 0 else y)
        return CrossSection([[(y, 0), (low, -far), (far, -far), (far, far), (high, far)]])

    @property
    def wall_y(self) -> float:
        """Rear wall of the case; the hinge sticks out radius - wall_y."""
        if self.open_angle >= 180:
            half = np.radians(self.open_angle - 180) / 2 if not self.lean_walls else 0.0
            return -min(self.lid_height, self.bottom_height) * float(np.tan(half))
        return min(self.radius, *(self.bevel_share * high / float(np.tan(np.radians(b)))
                                  for high, b in zip((self.lid_height, self.bottom_height), self.bevels)))

    @property
    def stick_out(self) -> float:
        return self.radius - self.wall_y

    def bevel(self, up: int, half: float = 200) -> Manifold:
        if self.open_angle >= 180:
            side = CrossSection([[(-50, 0), (50, 0), (50, 50), (-50, 50)]])
            behind = self.outside(up) ^ (side if up > 0 else side.mirror((0, 1)))
            return self.solid(behind, -half, half) if self.wall_lean(up) else Manifold()
        far = self.radius + 5
        z = up * float(np.tan(np.radians(self.bevels[0 if up > 0 else 1]))) * far
        wedge = [(0.0, 0.0), (far, 0.0), (far, z)]
        return along_x(wedge if up > 0 else wedge[::-1], -half, half)

    # ------------------------------------------------ outlines, in the YZ plane
    def tip(self, r: float, up: int) -> float:
        """Height above or below the parting plane at which the chin meets the wall."""
        c = np.radians(self.chin_of(up))
        return float((r - self.wall_y * np.cos(c)) / np.sin(c))

    def outline(self, r: float, up: int) -> CrossSection:
        """Of the knuckle (up=1) or an ear (up=-1): a cylinder that runs on into the wall."""
        if self.open_angle < 180:
            return CrossSection.circle(r, 180)      # it rests on the bevel
        y, z = self.wall_y, up * self.tip(r, up)
        root = [(y, 0.0), (y, z), (y - 3, z + up * 3 / np.tan(np.radians(self.chin_of(up)))), (y - 3, 0.0)]
        shape = CrossSection.batch_hull([CrossSection.circle(r, 180), outline(root if up > 0 else root[::-1])])
        # The arm may not cut the corner through the other half.
        other = [(-50.0, 0.0), (y, 0.0), (y, -up * 50.0), (-50.0, -up * 50.0)]
        shape = shape - outline(other if up < 0 else other[::-1]) + CrossSection.circle(r, 180)
        return shape

    def pocket(self, r: float, up: int) -> CrossSection:
        """Room for the knuckle in the bottom (up=1) or for an ear in the lid (up=-1).

        Seen from the half it is cut in: all that passes as the lid opens and comes out."""
        turns = np.linspace(0, -up * self.open_angle, int(self.open_angle) + 1)
        out_way = self.way_out if up > 0 else self.way_out + self.insertion_angle + 180
        room = CrossSection()
        for part in (CrossSection.circle(r, 180), self.outline(r, up) ^ self.outside(up)):
            part = part.hull().offset(self.radial_gap, quality=180)
            there = part.rotate(-up * self.insertion_angle if up > 0 else 0)
            room += swept(part, turns) + CrossSection.batch_hull([there, shift(there, 25, out_way)])
        return room

    @staticmethod
    def solid(c: CrossSection, x0: float, x1: float) -> Manifold:
        return c.extrude(x1 - x0).rotate((90, 0, 90)).translate((x0, 0, 0))

    # ------------------------------------------------ parts
    @cached_property
    def ears(self) -> Manifold:
        x0, x1, c = self.x_ear, self.x_end, self.ear_chamfer
        full = self.outline(self.radius, -1)
        whole = self.solid(full, x0, x1 - c) + Manifold.batch_hull([
            self.solid(full, x1 - c - 0.01, x1 - c), self.solid(full.offset(-c, quality=180), x1 - 0.01, x1)])
        return both(whole - self.cone(self.hollow_r, self.cone_gap) - self.slot())

    def cut_bottom(self, m: Manifold, bevel: bool = True) -> Manifold:
        """Bottom half with this hinge worked in; its rear wall must lie at wall_y."""
        m = m - self.bevel(-1) if bevel else m
        space = self.solid(self.pocket(self.knuckle_r, 1), -self.x_ear, self.x_ear)
        # Hollow and slot reach into the case too, so take the ears' place out first.
        place = both(self.solid(self.outline(self.radius, -1), self.x_ear, self.x_end - self.ear_chamfer))
        return m - space - place + self.ears

    def cut_lid(self, m: Manifold, bevel: bool = True) -> Manifold:
        m = m - self.bevel(1) if bevel else m
        space = both(self.solid(self.pocket(self.radius, -1), self.x_knuckle, self.x_end + self.end_gap))
        return m - space + self.solid(self.outline(self.knuckle_r, 1), -self.x_knuckle, self.x_knuckle) + self.cones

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


def notch(h: Behind) -> float:
    """How far the opening in the lid's rear wall reaches above the ears."""
    wall = h.pocket(h.radius, -1) ^ CrossSection([[(h.wall_y - 0.02, 0), (h.wall_y, 0), (h.wall_y, 40), (h.wall_y - 0.02, 40)]])
    at_wall = float(np.sqrt(max(0.0, h.radius ** 2 - h.wall_y ** 2)))
    return float(wall.bounds()[3]) - at_wall


def check_behind(h: Behind) -> list[Check]:
    out = [c for c in check(h) if c.what != "slot hidden when closed"]
    seen = slot_seen(h)
    # Up to 0.5 mm is a glimpse through the gap between ear and lid.
    out.append(Check("slot hidden when closed", True if seen < 0.05 else None if seen < 0.5 else False,
                     f"{seen:.2f} mm of its mouth shows"))
    return out


def main() -> None:
    settings: dict[str, float] = {}
    for arg in sys.argv[1:]:
        name, _, value = arg.partition("=")
        if name not in Behind.__dataclass_fields__:
            raise SystemExit(f"unknown setting {name!r}; there are: {', '.join(Behind.__dataclass_fields__)}")
        settings[name] = float(value)
    h = replace(Behind(), **settings)
    name = "custom" if settings else "test"
    OUT.mkdir(parents=True, exist_ok=True)
    export(h.bottom, OUT / f"{name}_bottom.stl")
    export(h.lid.rotate((180, 0, 0)), OUT / f"{name}_lid.stl")
    print(f"sticks out {h.stick_out:.2f} mm; opening above the ears {notch(h):.2f} mm")
    if not show(check_behind(h)):
        raise SystemExit("some checks failed")


if __name__ == "__main__":
    main()
