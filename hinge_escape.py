"""How well the hinge holds: how far the ears must open before the lid gets out.

  uv run hinge_escape.py                      the cases in CASES
  uv run hinge_escape.py -7,52,110 0,45,110   slot angle, insertion angle, opening angle

The rear bevels of lid and bottom are even here. The slot splits each ear in two jaws. For the lid closed, and again fully open, this
looks for the way out, in any direction, for which the jaws have to open least. The hold
is that opening, both jaws together, in mm. It compares angles; it is not a force.

Everything but the jaws is rigid, so the lid's pocket closes off some ways out. The lid
does not turn on its way out. Steps are 0.1 mm for the lid and 0.005 mm for each jaw: fine enough
to see what 0.1 mm of snap does.
"""
import heapq
import math
import sys
from concurrent.futures import ProcessPoolExecutor
from dataclasses import replace

import numpy as np
from manifold3d import CrossSection

from hinge_draw import side
from hinge_flats import Hinge
from hinge_shapes import turn

STEP = 0.1
TOUCH = 0.001       # mm2 of overlap that does not count: more would let corners through
LID_HEIGHT = 13.6
CASES = [(30.0, 15.0, 110.0), (-12.0, 15.0, 100.0), (-12.0, 57.0, 100.0), (-7.0, 52.0, 110.0), (0.0, 45.0, 110.0)]


def jaws(ear: CrossSection, way_out: float) -> list[tuple[CrossSection, float, float]]:
    """The two halves of the ear beside the slot, each with the direction it opens in."""
    out = []
    for sign in (1, -1):
        half = CrossSection([[(-20, 0), (20, 0), (20, 20), (-20, 20)]])
        if sign < 0:
            half = half.mirror((0, 1))
        a = math.radians(way_out)
        out.append((ear ^ half.rotate(way_out), -sign * math.sin(a), sign * math.cos(a)))
    return out


def hold(h: Hinge, lid_angle: float) -> float:
    x = h.x_ear + 0.03
    lid = side(turn(h.cut_lid(h.test_block(LID_HEIGHT)), lid_angle), x)
    bottom = side(h.bottom, x).simplify(0.002)
    cone = (lid ^ CrossSection.circle(h.hollow_r + 0.02, 180)).simplify(0.002)
    pocket = (lid - CrossSection.circle(h.radius + 0.1, 180)).simplify(0.002)
    rigid = bottom + CrossSection.circle(h.radius, 180)
    return escape(cone, pocket, rigid, jaws(bottom ^ CrossSection.circle(h.radius + 0.01, 180), h.way_out))


def escape(cone: CrossSection, pocket: CrossSection, rigid: CrossSection,
           both_jaws: list[tuple[CrossSection, float, float]]) -> float:
    """Least opening of the jaws that lets the cone out; pocket and rigid may not overlap."""
    def opening(i: int, j: int) -> float:
        """How far the jaws must open with the lid moved by i, j steps."""
        move = (i * STEP, j * STEP)
        if (pocket.translate(move) ^ rigid).area() > 0.03:
            return math.inf
        moved, total = cone.translate(move), 0.0
        for jaw, y, z in both_jaws:
            def clear(s: float) -> bool:
                return bool((jaw.translate((y * s, z * s)) ^ moved).area() < TOUCH)
            far = next((s for s in np.arange(0, 4.01, 0.1).tolist() if clear(s)), math.inf)
            if far == math.inf:
                return far
            near = max(far - 0.1, 0.0)
            while far - near > 0.005:
                middle = (near + far) / 2
                near, far = (near, middle) if clear(middle) else (middle, far)
            total += far
        return total

    todo = [(0.0, 0.0, 0, 0)]
    known: dict[tuple[int, int], float] = {}
    done: set[tuple[int, int]] = set()
    while todo:
        worst, _, i, j = heapq.heappop(todo)
        if (i, j) in done:
            continue
        done.add((i, j))
        if math.hypot(i, j) * STEP > 6.5:
            return worst
        for k in ((i + a, j + b) for a in (-1, 0, 1) for b in (-1, 0, 1)):
            if k not in done:
                if k not in known:
                    known[k] = opening(*k)
                if known[k] < math.inf:
                    heapq.heappush(todo, (max(worst, known[k]), -math.hypot(*k), *k))
    return math.inf


def both_ends(h: Hinge) -> tuple[float, float]:
    return hold(h, 0), hold(h, h.open_angle - 0.5)


def main() -> None:
    cases = [tuple(float(v) for v in arg.split(",")) for arg in sys.argv[1:]] or CASES
    hinges = [replace(Hinge(), slot_lean=s, insertion_angle=i, open_angle=o, bevel_shift=0) for s, i, o in cases]
    print("slot angle  insertion angle  opening angle  overhang  hold closed  hold fully open")
    with ProcessPoolExecutor(5) as pool:
        for h, (closed, opened) in zip(hinges, pool.map(both_ends, hinges)):
            print(f"{h.slot_lean:10g}  {h.insertion_angle:15g}  {h.open_angle:13g}  {h.flat_lean:8g}  "
                  f"{closed:11.2f}  {opened:15.2f}")


if __name__ == "__main__":
    main()
