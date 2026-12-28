"""The flush hinge of hinge_flats.py with one flat on each cone instead of two.

  uv run hinge_one_flat.py                             build and check all versions
  uv run hinge_one_flat.py slot_lean=60 flat_offset=1  the same with other settings, saved as custom_*.stl
  uv run hinge_one_flat_draw.py                        cutaways and 3D pictures

Each cone is round but for one flat, and the slot is as wide as that: from its flat side, low and in front, to where
it touches the hollow, high and at the rear. Two things follow from that.

  The lid can go in at any angle.  The flat faces up when the lid is printed upside down, as long as slot_lean +
      insertion_angle is between 0 and 180 degrees. So it never overhangs. Of two flats one always faces down,
      and that limits the sum to 45 degrees.
  The slot can lean any way forward.  Its high side is no wall but the way of the cone itself: a groove with sides
      at 45 degrees along the axis. That prints without support even when the slot lies level.

With rear_flat the flat is on the other side, high and at the rear. It then faces down when printed, so
slot_lean + insertion_angle is at most 45 degrees.

What does limit them is the lid: up to slot_lean + insertion_angle = open_angle / 2 the pocket for the ears needs no
more room than the closed lid gives it. So a slot further forward, with more ear on top, asks for a smaller insertion angle.
"""
import sys
from concurrent.futures import ProcessPoolExecutor
from dataclasses import dataclass, replace
from functools import cached_property
from pathlib import Path
from typing import Any

import numpy as np
from manifold3d import Manifold

from hinge_flats import Check, Hinge, check, show, smallest
from hinge_shapes import across_slot, both, box, export, rod, turn

OUT = Path(__file__).parent / "case" / "hinge_test_one_flat"


@dataclass(frozen=True)
class OneFlat(Hinge):
    slot_lean: float = 15
    insertion_angle: float = 37
    flat_offset: float = 0.5        # from the axis to the slot's flat side: less holds better, more is a thicker cone
    rear_flat: bool = False         # the flat high and at the rear as the lid goes in, instead of low and in front
    flats_overlap: float = 0.1      # as much force as the 0.2 mm of two flats: the ear is stiffer this way
    lid_height: float = 12          # outside, above the parting plane

    @property
    def flat_lean(self) -> float:
        """How far the flat overhangs when the lid is printed upside down; 0 if it faces up."""
        down = float(np.sin(np.radians(self.slot_lean + self.insertion_angle)))
        return float(np.degrees(np.arcsin(max(0.0, down if self.rear_flat else -down))))

    @property
    def slot_mouth(self) -> float:
        face = self.hollow_r * (1 - (self.side_gap - self.cone_gap) / self.depth)
        return float(np.sqrt(face ** 2 - self.flat_offset ** 2))

    @property
    def cone_thick(self) -> float:
        """At its base, from the flat to the round side."""
        return self.cone_r + self.flat_offset

    def flat_side(self, u: float) -> float:
        """From the axis to the slot's flat side, at a distance u along the slot. It has the whole taper."""
        return self.flat_offset + self.flats_overlap / self.flats_travel * (u - self.slot_mouth)

    def below(self, far: float, more: float = 0.0, start: float | None = None) -> Manifold:
        """All that lies on the round side of the slot's flat side, from u = start to far."""
        near, wide = -far if start is None else start, 4 * self.radius
        points = [(near, -wide), (far, -wide), (far, self.flat_side(far) + more), (near, self.flat_side(near) + more)]
        if self.rear_flat:
            points = [(u, -v) for u, v in reversed(points)]
        return across_slot(points, -30, 30, self.way_out)

    def slot(self) -> Manifold:
        end, out = -self.points_overlap / 2, 15
        rise = self.points_overlap / 2 / self.points_travel * out
        way = Manifold.batch_hull([self.cone(self.hollow_r, end), self.along_slot(self.cone(self.hollow_r, end + rise), out)])
        return way ^ self.below(self.diameter + 12, start=0)

    @cached_property
    def cones(self) -> Manifold:
        whole = self.cone(self.cone_r).trim_by_plane((1, 0, 0), self.x_knuckle - 0.01)
        return both(turn(whole ^ self.below(self.diameter + 1, self.flats_overlap), -self.insertion_angle))

    @property
    def extra_cut(self) -> float:
        """What the ears need cut out of the lid to go in, beyond the room they need when it is closed. In mm3."""
        block = self.test_block(self.lid_height)
        room = both(rod(self.radius + self.radial_gap, self.x_knuckle, self.x_end + self.end_gap))
        return float((block - self.bevel(1) - room - self.cut_lid(block)).volume())

    @property
    def barrel_cut(self) -> float:
        """What the knuckle loses to pass the edge in front of the hinge, in mm."""
        passes = (self.knuckle_r + self.radial_gap) * float(np.cos(np.radians(self.slot_lean))) - self.way_in_gap
        return max(0.0, self.knuckle_r - passes)

    @property
    def lifts(self) -> float:
        """How far the closed lid goes straight up before the ears stop it, in mm; 3 at most."""
        cones, ears = self.cones, self.ears
        return next((d for d in np.arange(0.05, 3, 0.05).tolist() if (cones.translate((0, 0, d)) ^ ears).volume() > 0.02), 3.0)

    @cached_property
    def lid(self) -> Manifold:
        return self.cut_lid(self.test_block(self.lid_height))


# The lowest insertion angle there is; and the most forward slot that leaves the barrel, the lid's knuckle, whole.
LOWEST = {
    "in0_front": OneFlat(slot_lean=52, insertion_angle=0),
    "in0_front_opens115": OneFlat(slot_lean=57, insertion_angle=0, open_angle=115),
    "in0_rear": OneFlat(slot_lean=45, insertion_angle=0, rear_flat=True)}
WHOLE_BARREL = {
    "barrel_front": OneFlat(slot_lean=15, insertion_angle=37),
    "barrel_front_opens115": OneFlat(slot_lean=15, insertion_angle=42, open_angle=115),
    "barrel_rear": OneFlat(slot_lean=15, insertion_angle=30, rear_flat=True)}
VERSIONS = LOWEST | WHOLE_BARREL


# ---------------------------------------------------------------- checks
def across(h: OneFlat) -> np.ndarray:
    """Unit vector square to the slot, from its round side to its flat side."""
    a = np.radians(h.way_out)
    return np.array([0, -np.sin(a), np.cos(a)])


def blocked(h: OneFlat, lid_angle: float, dist: float) -> float:
    """How far the slot is too narrow for the +X cone here: what its two sides must give together."""
    c, ear, n = h.along_slot(turn(h.cones, lid_angle), dist).trim_by_plane((1, 0, 0), 0), h.ears.trim_by_plane((1, 0, 0), 0), across(h)
    return sum(smallest(lambda s: bool((ear.trim_by_plane(tuple(k * n), 0).translate(tuple(k * n * s)) ^ c).volume() < 1e-5), h.diameter)
               for k in (1, -1))


def check_one_flat(h: OneFlat) -> list[Check]:
    ours = ("snap of the", "no snap", "held at other")
    out = [c for c in check(h) if not c.what.startswith(ours)]
    path = np.r_[0, 0.05, np.arange(0.1, 1, 0.1), np.arange(1, h.diameter + 1, 0.25)]
    over = np.array([blocked(h, h.insertion_angle, float(d)) for d in path])
    last, start = path[over >= 0.85 * over.max()].min(), path[over > 0.005].max(initial=0)
    wanted = h.flats_overlap + h.points_overlap / 2
    out.append(Check("snap", bool(over[0] < 0.02 and abs(over.max() - wanted) < 0.03 and last < 0.3),
                     f"{over.max():.2f} mm across the slot, starts {start:.1f} mm before home, lets go in the last {last:.2f} mm"))
    held = {t: max(blocked(h, t, d) for d in (0.3, 0.6, 1.0, 1.5, 2.0, 3.0, 4.0)) for t in sorted({*range(0, int(h.open_angle), 15), int(h.open_angle)})}
    out.append(Check("held at other angles", True if min(held[0], held[int(h.open_angle)]) > 0.6 else None,
                     "blocked by " + ", ".join(f"{v:.1f} at {t}" for t, v in held.items())))
    case = h.bottom - both(rod(h.radius + 0.01, h.x_ear, h.x_end)) - box(-h.x_ear, h.x_ear, -20, 20, -20, 20)
    hit = max((h.along_slot(turn(h.cones, h.insertion_angle), float(d)) ^ case).volume() for d in np.arange(0, 16, 0.5))
    out.append(Check("cones clear the case beside the ears", hit < 0.01, f"{hit:.3f} mm3 in the way"))
    out.append(Check("barrel whole", True if h.barrel_cut < 0.005 else None, f"{h.barrel_cut:.2f} mm cut off"))
    out.append(Check("closed lid does not lift", True if h.lifts < 0.2 else None, f"goes up {h.lifts:.2f} mm before the ears stop it"))
    out.append(Check("no extra cutouts in the lid", h.extra_cut < 0.05, f"{h.extra_cut:.2f} mm3"))
    return out


def build(item: tuple[str, OneFlat]) -> list[Check]:
    name, h = item
    export(h.bottom, OUT / f"{name}_bottom.stl")
    export(h.lid.rotate((180, 0, 0)), OUT / f"{name}_lid.stl")
    return check_one_flat(h)


def main() -> None:
    OUT.mkdir(parents=True, exist_ok=True)
    todo = VERSIONS
    if len(sys.argv) > 1:
        settings: dict[str, Any] = {}
        for arg in sys.argv[1:]:
            name, _, value = arg.partition("=")
            if name not in OneFlat.__dataclass_fields__:
                raise SystemExit(f"unknown setting {name!r}; there are: {', '.join(OneFlat.__dataclass_fields__)}")
            settings[name] = float(value)
        todo = {"custom": replace(OneFlat(), **settings)}
    good = True
    with ProcessPoolExecutor(3) as pool:
        for (name, h), checks in zip(todo.items(), pool.map(build, todo.items())):
            print(f"{name}: slot {h.slot_lean:g} deg forward, lid in at {h.insertion_angle:g} deg, cone {h.cone_thick:.1f} mm thick")
            good &= show(checks)
    if not good:
        raise SystemExit("some checks failed")


if __name__ == "__main__":
    main()
