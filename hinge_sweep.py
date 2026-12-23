"""Sweep of slot, insertion and opening angle together: sweep.csv.

  uv run hinge_sweep.py                    about a minute on four cores
  uv run hinge_sweep.py slot_share=0.38    the same for another version

A version counts only if the slot is hidden when closed; the rest is not worked out.
The hold is that of hinge_escape.py. Overhang and notch are costs, not limits:
  overhang  how far the cones' flats lean from vertical when the lid is printed
  notch     how much higher than the bevel the lid's rear wall is cut away, mm
"""
import csv
import math
import sys
from concurrent.futures import ProcessPoolExecutor
from dataclasses import replace
from typing import NamedTuple

import numpy as np

from hinge_draw import side
from hinge_escape import LID_HEIGHT, both_ends
from hinge_flats import OUT, Hinge, one_hinge
from hinge_study import inside, seen_from_behind

OPENINGS = [95.0, 100.0, 110.0, 120.0]
FORWARD = [0.0, 15.0, 30.0, 45.0]       # and as far back as stays hidden
INSERTIONS = [float(v) for v in range(20, 121, 10)]


class Row(NamedTuple):
    slot_lean: float
    insertion_angle: float
    open_angle: float
    overhang: float
    notch: float
    seen: float
    closed: float
    opened: float


def furthest_back(h: Hinge) -> float:
    """The most backward slot, in whole degrees, that stays out of the open rear bevel."""
    half = math.degrees(math.asin(h.half_slot(h.hollow_r) / h.hollow_r))     # widest at the hollow
    return -math.floor(90 - h.lid_bevel - half)


def case(h: Hinge) -> Row:
    x = h.x_ear + 0.3
    lid = side(h.cut_lid(h.test_block(LID_HEIGHT)), x).simplify(0.006)
    seen = seen_from_behind(h, lid + side(h.bottom, x).simplify(0.006))
    heights = np.arange(0.05, LID_HEIGHT, 0.05)
    solid = inside(lid, np.c_[np.full(len(heights), h.radius - 0.02), heights])
    window = float(heights[solid].min()) if solid.any() else LID_HEIGHT
    notch = max(0.0, window - h.radius * math.tan(math.radians(h.lid_bevel)) - 0.1)
    closed, opened = both_ends(h) if seen <= h.radial_gap else (math.nan, math.nan)
    return Row(h.slot_lean, h.insertion_angle, h.open_angle, h.flat_lean, notch, seen, closed, opened)


def sweep(base: Hinge) -> list[Row]:
    todo = []
    for o in OPENINGS:
        h = replace(base, open_angle=o, insertion_angle=0)
        todo += [replace(h, slot_lean=s, insertion_angle=i)
                 for s in [furthest_back(h), *FORWARD] for i in INSERTIONS if i <= o]
    with ProcessPoolExecutor() as pool:
        return list(pool.map(case, todo, chunksize=2))


def main() -> None:
    base = one_hinge(["bevel_shift=0", *sys.argv[1:]])
    rows = sweep(base)
    name = "sweep.csv" if base == Hinge(bevel_shift=0) else "custom_sweep.csv"
    with open(OUT / name, "w", newline="", encoding="utf8") as f:
        out = csv.writer(f)
        out.writerow(Row._fields)
        out.writerows([[round(v, 2) for v in row] for row in rows])
    hidden = [r for r in rows if not math.isnan(r.closed)]
    print(f"{len(rows)} versions, {len(hidden)} with a hidden slot. Best by the weaker of the two holds:")
    print("opening  overhang<=  slot  insertion  overhang  notch  hold closed  hold open")
    for o in OPENINGS:
        for limit in (45, 60, 90):
            fits = [r for r in hidden if r.open_angle == o and r.overhang <= limit]
            if fits:
                r = max(fits, key=lambda r: (min(r.closed, r.opened), r.closed + r.opened))
                print(f"{o:7g}  {limit:10d}  {r.slot_lean:4g}  {r.insertion_angle:9g}  {r.overhang:8g}  "
                      f"{r.notch:5.1f}  {r.closed:11.1f}  {r.opened:9.1f}")


if __name__ == "__main__":
    main()
