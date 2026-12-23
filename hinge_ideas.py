"""New ideas that keep the slot hidden, against the current design: ideas.csv.

  uv run hinge_ideas.py                 about a minute on four cores
  uv run hinge_ideas.py off-centre      only the ideas whose name starts so

narrow       a narrower slot, and so a thinner cone
off-centre   slot and flats moved off the axis. The flat that faces down when the lid is
             printed gets small, the other one large; width between them stays the same
uneven       the lid loses less of its rear edge and the bottom more; together they still
             give the opening angle. This hides a slot that leans further back.
             The other way round (negative) it saves notches: see hinge_picks.py

"ledge" is how far the flat that faces down sticks out from the knuckle, in mm. With an
overhang above 45 degrees that is the length that prints over nothing.
"""
import csv
import math
import sys
from concurrent.futures import ProcessPoolExecutor
from dataclasses import dataclass, replace
from functools import cached_property

from manifold3d import Manifold

from hinge_flats import OUT, Hinge
from hinge_shapes import across_slot, along_x, both, go, turn
from hinge_sweep import case


@dataclass(frozen=True)
class Idea(Hinge):
    offset: float = 0.0         # slot and flats off the axis, to the rear for an upright slot
    bevel_shift: float = 0.0    # degrees taken from the lid's bevel and given to the bottom's, or back

    def aside(self, m: Manifold) -> Manifold:
        return go(m, self.offset, self.way_out - 90)

    def slot(self) -> Manifold:
        far, near = self.half_slot(self.diameter + 1), self.half_slot(0)
        sides = across_slot([(0, -near), (self.diameter + 1, -far), (self.diameter + 1, far), (0, near)],
                            self.x_ear - 1, self.x_end + 1, self.way_out)
        end, out = -self.points_overlap / 2, 15
        rise = self.points_overlap / 2 / self.points_travel * out
        return self.aside(sides) ^ Manifold.batch_hull([
            self.cone(self.hollow_r, end), self.along_slot(self.cone(self.hollow_r, end + rise), out)])

    @cached_property
    def cones(self) -> Manifold:
        far = self.diameter + 1
        lead, trail = self.half_flats(-far), self.half_flats(far)
        flats = across_slot([(-far, -lead), (far, -trail), (far, trail), (-far, lead)], -20, 20, self.way_out)
        whole = self.cone(self.cone_r).trim_by_plane((1, 0, 0), self.x_knuckle - 0.01)
        return both(turn(whole ^ self.aside(flats), -self.insertion_angle))

    @property
    def lid_bevel(self) -> float:
        return self.open_angle / 2 - self.bevel_shift

    def bevel(self, up: int, half: float = 200) -> Manifold:
        far = self.radius + 5
        z = up * math.tan(math.radians(self.lid_bevel if up > 0 else self.open_angle - self.lid_bevel)) * far
        wedge = [(0.0, 0.0), (far, 0.0), (far, z)]
        return along_x(wedge if up > 0 else wedge[::-1], -half, half)

    @property
    def ledge(self) -> float:
        return self.depth * (1 - self.slot_share) - self.offset


IDEAS: dict[str, dict[str, float]] = {
    "current": {},
    "narrow": {"slot_share": 0.36},
    "off-centre": {"offset": 0.8},
    "uneven": {"bevel_shift": 10.0},
}
# Slot, insertion, opening. The slot of "uneven" goes 10 degrees further back.
PLACES = [(s, i, o) for o, back in ((100.0, -11.0), (110.0, -6.0), (120.0, -1.0))
          for s in (back, 15.0, 40.0) for i in (50.0, 60.0, 70.0)]


def main() -> None:
    names = [n for n in IDEAS if not sys.argv[1:] or any(n.startswith(a) for a in sys.argv[1:])]
    todo = []
    for name in names:
        for s, i, o in PLACES:
            back = IDEAS[name].get("bevel_shift", 0.0) if s < 0 else 0.0
            todo.append((name, replace(Idea(**IDEAS[name]), slot_lean=s - back, insertion_angle=i, open_angle=o)))
    with ProcessPoolExecutor() as pool:
        rows = list(pool.map(case, [h for _, h in todo], chunksize=2))
    lines: list[list[object]] = [[name, *(round(v, 2) for v in r), round(h.ledge, 2)] for (name, h), r in zip(todo, rows)]
    head: list[object] = ["idea", *rows[0]._fields, "ledge"]
    if names == list(IDEAS):
        with open(OUT / "ideas.csv", "w", newline="", encoding="utf8") as f:
            csv.writer(f).writerows([head, *lines])
    for line in [head, *lines]:
        print("  ".join(f"{v!s:>15}" if k in (2,) else f"{v!s:>10}" for k, v in enumerate(line)))


if __name__ == "__main__":
    main()
