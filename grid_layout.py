"""Layout for a case of 2 x 6 gridfinity cells: 83.5 x 251.5 mm outside, nothing stacked.

    uv run --group plan grid_layout.py                      # the layout
    uv run --group plan grid_layout.py --wall 1.4 --out try     # try something

Writes OUT.png and OUT.csv (all positions), and prints how much room is left and anything
that is too close. Every field of GridPlan is an option. GRID_LAYOUT.md explains the choices.

Unlike in hinge_layout.py the size is given, and what counts is the room that is left.
X to the right, Y to the back, from the front left outside corner of the case.
"""
import argparse
from collections.abc import Sequence
from dataclasses import dataclass, fields
from math import sqrt
from pathlib import Path

from shapely.affinity import scale
from shapely.geometry import Point, Polygon, box
from shapely.ops import unary_union

import inventory as inv
from hinge_layout import Plan, Thing, stepped, text_size, write_csv, write_png
from layout import CLR, SHAFT_EXTRA, TEXT, socket_text

TOL = 6e-3
CELL = 42.0     # gridfinity


@dataclass(frozen=True)
class GridPlan:
    """Settings in mm. Those of hinges and clasp are the same as in Plan."""
    cells_x: int = 6
    cells_y: int = 2
    wall: float = 1.5           # least material between voids
    label_gap: float = 0.7      # around labels
    text: float = 4.3           # font size
    edge: float = Plan.edge     # outer wall
    label_edge: float = 1.7     # from the front labels to the outside
    back_edge: float = 5.5      # the bevels take 4 mm off there
    hinge_width: float = Plan.hinge_width
    hinge_depth: float = Plan.hinge_depth
    hinge_offset: float = Plan.hinge_offset
    clasp_width: float = Plan.clasp_width
    clasp_depth: float = Plan.clasp_depth
    ratchet_x: float = 2.2      # left end of the ratchet
    metric_big: int = 7         # this many metric sockets lie along the ratchet's shaft, the others in a block
    columns: int = 4            # of that block
    pitch: float = 13.8         # of the columns in both blocks
    block_room: float = 0.7     # extra in front of the metric block: its last label is in the rounded corner
    latch_room: float = 1.6     # extra between clasp and finger cutout: in the lid, the latch goes deeper
    disk_room: float = 2.0      # extra in front of the disk, also for the lid
    twelve_gap: float = 2.0     # between the 12-points
    imperial_big: int = 5       # this many imperial sockets lie right of the others, behind the ratchet's neck and head
    big_room: float = 0.7       # extra between those: below the hinge and between the hinges, pockets in the lid differ
    imperial_columns: int = 3   # of the block of small ones, which has two rows
    finger_end: float = 14.0    # the finger cutouts go on this far past the start of the ratchet's neck

    @property
    def length(self) -> float:
        return self.cells_x * CELL - 0.5

    @property
    def depth(self) -> float:
        return self.cells_y * CELL - 0.5


# ---------------------------------------------------------------- spacing
class Space:
    """The spacing rules of one plan."""

    def __init__(self, p: GridPlan) -> None:
        self.p = p

    def size(self, text: str) -> tuple[float, float]:
        w, h = text_size(text)
        return w * self.p.text / TEXT, h * self.p.text / TEXT

    def slack(self, a: Thing, b: Thing) -> float:
        """Room left between two things beyond the minimum; negative is too close."""
        return min(float(s.distance(t)) - (self.p.label_gap if s is a.label or t is b.label else self.p.wall)
                   for s in (a.void, a.label) if s is not None for t in (b.void, b.label) if t is not None)

    def closest(self, group: Sequence[Thing], others: Sequence[Thing]) -> float:
        return min(self.slack(a, b) for a in group for b in others)

    def down(self, group: Sequence[Thing], onto: Sequence[Thing]) -> list[Thing]:
        """Dropped from behind onto the others, until something is as close as allowed."""
        start = max(t.bounds[3] for t in onto) + 9 - min(t.bounds[1] for t in group)
        group, way = move(group, 0, start), 0.0
        while (room := self.closest(move(group, 0, -way), onto)) > 1e-4:
            way += room
            assert way < 200, "nothing there to drop onto"
        return move(group, 0, -way)

    def up(self, group: Sequence[Thing], to: Sequence[Thing]) -> float:
        """How far the group can move to the back."""
        way = 0.0
        while (room := self.closest(move(group, 0, way), to)) > 1e-4:
            way += room
            if way > self.p.depth:
                break
        return way

    def socket(self, s: inv.Socket, x: float, *, top: float | None = None, bottom: float = 0.0, name: str = "socket") -> Thing:
        """Socket with its label below, placed by its top or its bottom."""
        r, text = (s[3] + CLR) / 2, socket_text(s)
        y = bottom + r if top is None else top - r
        w, h = self.size(text)
        high = y - r - self.p.label_gap
        return Thing(f"{s[0]} {name}", Point(x, y).buffer(r, 64), text, box(x - w / 2, high - h, x + w / 2, high))

    def pack(self, row: Sequence[inv.Socket]) -> list[float]:
        """Centres in x, from the left edge of the first, for sockets that line up at one side."""
        rs = [(s[3] + CLR) / 2 for s in row]
        ws = [self.size(socket_text(s))[0] / 2 for s in row]
        xs = [rs[0]]
        for i in range(1, len(row)):
            near = sqrt((rs[i - 1] + rs[i] + self.p.wall) ** 2 - (rs[i - 1] - rs[i]) ** 2)
            xs.append(xs[-1] + max(near, ws[i - 1] + ws[i] + self.p.label_gap))
        return xs


def move(ts: Sequence[Thing], dx: float, dy: float) -> list[Thing]:
    return [t.at(dx, dy) for t in ts]


def solid(t: Thing) -> Polygon:
    assert t.void is not None
    return t.void


# ---------------------------------------------------------------- the plan
@dataclass(frozen=True)
class Layout:
    things: list[Thing]
    hardware: list[Thing]
    cuts: list[Thing]
    spare: dict[str, float]


def ratchet(p: GridPlan) -> tuple[Thing, float]:
    """Lying as before, on y = 0, and where its neck starts. The shaft's void is wider from the finger cutout on."""
    r = inv.RATCHET
    end, half = p.ratchet_x + r["length"] + CLR, (r["shaft_dia"] + CLR) / 2
    neck, wide = end - r["neck_end"], half + SHAFT_EXTRA / 2
    head = Point(end - (r["head_dia"] + CLR) / 2, 0).buffer((r["head_dia"] + CLR) / 2, 64)
    cone = unary_union([box(neck - 0.01, -wide, neck, wide), head]).convex_hull
    shaft = box(p.ratchet_x, -half, neck, half)
    return Thing("ratchet", unary_union([shaft, box(neck - 3, -wide, neck, wide), cone])), neck


def build(p: GridPlan) -> Layout:
    s = Space(p)
    left, right = p.edge, p.length - p.edge
    half, mid = p.hinge_width / 2, p.length / 2
    hinges = [Thing("hinge", box(c - half, p.depth - p.hinge_depth, c + half, p.depth))
              for c in (p.hinge_offset + half, mid, p.length - p.hinge_offset - half)]
    clasp = Thing("clasp", box(mid - p.clasp_width / 2, 0, mid + p.clasp_width / 2, p.clasp_depth))
    back = p.depth - p.back_edge
    # A wall that things keep p.wall from, at the back of the case.
    behind = [*hinges, Thing("rear edge", box(0, back + p.wall, p.length, p.depth))]

    def to_the_back(t: Thing) -> Thing:
        """Between the hinges that is further than below them."""
        t = t.at(0, back - 25 - t.bounds[3])
        return t.at(0, s.up([t], behind))

    # In front the large metric sockets, in line along the shaft, which takes them over the clasp.
    large, small = inv.METRIC_6PT[:p.metric_big], inv.METRIC_6PT[p.metric_big:]
    low = p.label_edge + max(s.size(socket_text(o))[1] for o in inv.METRIC_6PT) + p.label_gap
    metric = [s.socket(m, left + x, top=low + large[0][3] + CLR) for m, x in zip(large, s.pack(large))]

    # The small ones in a block in the corner, the smallest in front.
    block: list[Thing] = []
    for i in reversed(range(0, len(small), p.columns)):
        row = [s.socket(m, right - (small[0][3] + CLR) / 2 - (p.columns - 1 - j) * p.pitch, bottom=low + p.block_room)
               for j, m in enumerate(small[i:i + p.columns])]
        block += s.down(row, block) if block else row

    # Between clasp and block, in front of the ratchet's head: the disk on its edge.
    dia, flat = inv.DISC["dia"] + CLR, inv.DISC["thick"] + CLR
    x = (solid(clasp).bounds[2] + min(t.bounds[0] for t in block) - dia) / 2
    disk = Thing("driver disk", box(x, p.edge + p.disk_room, x + dia, p.edge + p.disk_room + flat))

    tool, neck = ratchet(p)
    tool, = s.down([tool], [*metric, *block, disk])
    shaft = solid(tool).intersection(box(0, 0, neck - 9, p.depth)).bounds

    # The extender behind the ratchet's handle. Its thick end is below the left hinge, where it is in nobody's way.
    e = inv.EXTENSION
    thick, high = e["female_len"] + CLR / 2, e["female_od"] + CLR
    lying = scale(stepped(0, e["length"] + CLR - thick, e["shaft_dia"] + CLR, thick, high), -1, 1, origin=(0, 0))
    extender = Thing("extender", lying).at(left + e["length"] + CLR, shaft[3] + p.wall + high / 2)

    # Three imperial sockets between its thin end and the back, then the small ones in a block.
    order, n = inv.IMPERIAL_6PT[::-1], len(inv.IMPERIAL_6PT) - 2 * p.imperial_columns
    some = order[p.imperial_big:n]
    x = solid(hinges[0]).bounds[2] + p.wall
    medium = [to_the_back(s.socket(o, x + dx)) for o, dx in zip(some, s.pack(some))]
    while s.closest(medium, [extender]) < -TOL and x < solid(hinges[0]).bounds[2] + p.wall + 2:     # past the step
        x += 0.05
        medium = [to_the_back(s.socket(o, x + dx)) for o, dx in zip(some, s.pack(some))]
    x = max(solid(extender).bounds[2], medium[-1].bounds[2]) + p.wall + (order[n][3] + CLR) / 2
    rows = [[s.socket(o, x + j * p.pitch) for j, o in enumerate(order[i:i + p.imperial_columns])]
            for i in (n, n + p.imperial_columns)]
    upper = [to_the_back(t) for t in rows[0]]
    lower = s.down(rows[1], [tool])
    room_b = s.closest(lower, upper)
    lower = move(lower, 0, room_b / 2)

    # The largest from there on, the first one below the middle hinge.
    heavy: list[Thing] = []
    x = max(t.bounds[2] for t in upper) + p.wall
    for o in order[:p.imperial_big]:
        t = s.socket(o, x + (o[3] + CLR) / 2)
        while s.closest([to_the_back(t)], [*upper, *lower]) < 0 or (heavy and s.closest([to_the_back(t)], heavy) < p.big_room):
            t = t.at(0.05, 0)
        heavy.append(to_the_back(t))
        x = heavy[-1].bounds[2]

    # 12-points behind the metric block, and the adapter in the corner behind those.
    twelve: list[Thing] = []
    x = right
    for o in inv.IMPERIAL_12PT:
        twelve.insert(0, s.socket(o, x - (o[3] + CLR) / 2, name="12-point"))
        x -= o[3] + CLR + p.twelve_gap
    twelve = s.down(twelve, [*block, tool])
    ra = (inv.REDUCER["body_dia"] + CLR) / 2
    x = solid(twelve[-2]).centroid.x
    adapter, = s.down([Thing("adapter", Point(x, 0).buffer(ra, 64))], twelve)
    room_a = s.closest([adapter], hinges)
    adapter = adapter.at(0, room_a / 2)

    # Finger cutouts along both sides of the shaft.
    x1, y = neck + p.finger_end, (solid(tool).bounds[1] + solid(tool).bounds[3]) / 2
    x0, x2 = max(t.bounds[2] for t in heavy[:1]) + p.wall, solid(metric[-1]).bounds[2] + p.wall
    label = min(t.bounds[1] for t in heavy[1:] if t.bounds[0] < x1 + 1) - p.label_gap
    cuts = [Thing("finger cutout, behind the shaft", box(x0, y, x1, label)),
            Thing("finger cutout, in front of it", box(x2, max(p.clasp_depth + p.latch_room, solid(disk).bounds[3]) + p.wall, x1, y))]

    things = [*metric, *block, disk, tool, extender, *medium, *upper, *lower, *heavy, *twelve, adapter]
    return Layout(things, [*hinges, clasp], cuts, {
        "extender to the sockets behind it": s.closest([extender], medium), "rows of the imperial block": room_b,
        "12-points to the large imperial ones": s.closest(twelve, heavy), "adapter": room_a,
        "ratchet to the block": s.closest([tool], block),
        "fingers behind the shaft": label - shaft[3], "in front of it": shaft[1] - solid(cuts[-1]).bounds[1]})


def problems(p: GridPlan, l: Layout) -> list[str]:
    s = Space(p)
    every = [*l.things, *l.hardware]
    bad = [f"{a.name} <-> {b.name}: {-gap:.2f} mm too close"
           for i, a in enumerate(every) for b in every[i + 1:] if (gap := s.slack(a, b)) < -TOL]
    def room(edge: float) -> Polygon:
        return box(edge, edge, p.length - edge, p.depth - p.back_edge).buffer(TOL)
    bad += [f"{t.name}: outside the case" for t in l.things
            if not room(p.edge).covers(t.void) or (t.label and not room(p.label_edge).covers(t.label))]
    return bad + [f"{t.name} <-> {c.name}: {-gap:.2f} mm too close" for t in every for c in l.cuts
                  if t.name != "ratchet" and (gap := s.slack(t, c)) < -TOL]


def main() -> None:
    ap = argparse.ArgumentParser(description=(__doc__ or "").splitlines()[0])
    for f in fields(GridPlan):
        ap.add_argument("--" + f.name.replace("_", "-"), type=type(f.default), default=f.default,
                        help=f"default {f.default}")
    ap.add_argument("--out", default="grid_layout", help="name of the .png and .csv, default grid_layout")
    args = vars(ap.parse_args())
    out = Path(__file__).parent / args.pop("out")
    p = GridPlan(**args)
    l = build(p)
    print(f"outside {p.length:.1f} x {p.depth:.1f} mm")
    print("spare: " + ", ".join(f"{k} {v:.2f}" for k, v in l.spare.items()))
    bad = problems(p, l)
    print(*bad, f"{len(bad)} problem(s)", sep="\n")
    write_csv(out.with_suffix(".csv"), l.things, l.hardware, l.cuts)
    write_png(out.with_suffix(".png"), l.things, l.hardware, l.cuts, p.length, p.depth,
              names=("extender", "adapter", "driver disk"))


if __name__ == "__main__":
    main()
