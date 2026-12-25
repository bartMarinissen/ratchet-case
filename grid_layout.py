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
from dataclasses import dataclass, fields, replace
from math import sqrt
from pathlib import Path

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
    label_gap: float = 0.8      # around labels
    text: float = 4.3           # font size
    edge: float = Plan.edge     # outer wall
    label_edge: float = 1.7     # from the front labels to the outside
    back_edge: float = 5.5      # the bevels take 4 mm off there
    hinge_width: float = Plan.hinge_width
    hinge_depth: float = Plan.hinge_depth
    hinge_offset: float = Plan.hinge_offset
    clasp_width: float = Plan.clasp_width
    clasp_depth: float = Plan.clasp_depth
    middle_hinge: float = 2.0   # moved this far to the right, for the thick end of the extender
    ratchet_x: float = 2.2      # left end of the ratchet
    metric_big: int = 7         # this many metric sockets lie along the ratchet's shaft, the others in a block
    columns: int = 4            # of that block
    pitch: float = 13.8         # of those columns
    block_room: float = 0.7     # extra in front of the block: its last label is in the rounded corner
    disk_room: float = 2.1      # extra between clasp and disk: in the lid, the latch goes deeper and the disk's pocket is wider
    twelve_gap: float = 3.0     # between the 12-points
    big_labelled: int = 2       # imperial sockets left of the extender,
    big_bare: int = 3           # and in front of it: these have no label
    between: int = 6            # and between the middle and the right hinge, after the one below the middle hinge
    step_room: float = 0.6      # extra between the last of those and the next one: their pockets in the lid are wider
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
              for c in (p.hinge_offset + half, mid + p.middle_hinge, p.length - p.hinge_offset - half)]
    clasp = Thing("clasp", box(mid - p.clasp_width / 2, 0, mid + p.clasp_width / 2, p.clasp_depth))
    back = p.depth - p.back_edge
    # A wall that things keep p.wall from, at the back of the case.
    behind = [*hinges, Thing("rear edge", box(0, back + p.wall, p.length, p.depth))]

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

    # Between those, in front of the ratchet's neck and head: the adapter, and the disk on its edge.
    ra = (inv.REDUCER["body_dia"] + CLR) / 2
    adapter = Thing("adapter", Point(min(t.bounds[0] for t in block) - p.wall - ra, p.edge + ra).buffer(ra, 64))
    dia, flat = inv.DISC["dia"] + CLR, inv.DISC["thick"] + CLR
    x, y = solid(adapter).bounds[0] - p.wall, p.clasp_depth + p.wall + p.disk_room
    disk = Thing("driver disk", box(x - dia, y, x, y + flat))
    front = [*metric, *block, adapter, disk]

    tool, neck = ratchet(p)
    tool, = s.down([tool], front)
    shaft = solid(tool).intersection(box(0, 0, neck - 9, p.depth)).bounds

    # 12-points behind the block.
    twelve: list[Thing] = []
    x = right
    for o in inv.IMPERIAL_12PT:
        twelve.insert(0, s.socket(o, x - (o[3] + CLR) / 2, name="12-point"))
        x -= o[3] + CLR + p.twelve_gap
    twelve = s.down(twelve, [*block, tool])

    # Large imperial sockets behind the shaft: some with a label, then some without, in front of the extender.
    order = inv.IMPERIAL_6PT[::-1]
    n, m_ = p.big_labelled, p.big_labelled + p.big_bare
    big = s.down([s.socket(o, left + x) for o, x in zip(order[:n], s.pack(order[:n]))], [tool])
    e = inv.EXTENSION
    thick, high = e["female_len"] + CLR / 2, e["female_od"] + CLR
    extender = Thing("extender", stepped(solid(hinges[1]).bounds[0] - p.wall - e["length"] - CLR, e["length"] + CLR - thick,
                                         e["shaft_dia"] + CLR, thick, high)).at(0, back - high / 2)
    bare = [replace(s.socket(o, x, bottom=0), text="", label=None) for o, x in zip(order[n:m_], s.pack(order[n:m_]))]
    bare = move(bare, 0, shaft[3] + p.wall)
    # As far to the left as they go, and each up to the extender: next to the shaft, walls in the lid get thin.
    shelf = Thing("shelf", box(0, back - (high + e["shaft_dia"] + CLR) / 2, p.length, p.depth))
    def raised(x: float) -> list[Thing]:
        return [t.at(0, s.up([t], [extender, shelf])) for t in move(bare, x, 0)]
    x = 0.0
    while s.closest(raised(x), big) < 0:
        x += 0.05
    bare = raised(x)

    # The others along the back: one below the middle hinge, then those between the hinges, and the smallest
    # below the right hinge. Those between the hinges get equal gaps.
    rest, k = order[m_:], 1 + p.between
    first = s.socket(rest[0], solid(extender).bounds[2] + p.wall + (rest[0][3] + CLR) / 2, top=back - 9)
    last = [s.socket(o, right - (o[3] + CLR) / 2 - (len(rest) - 1 - i) * p.pitch, top=back - 9)
            for i, o in enumerate(rest) if i >= k]
    first, *last = move([first, *last], 0, s.up([first, *last], behind))
    x0, voids = solid(hinges[1]).bounds[2] + p.wall, [o[3] + CLR for o in rest[1:k]]
    def between(gap: float) -> list[Thing]:
        return [s.socket(o, x0 + sum(voids[:i]) + i * gap + voids[i] / 2, top=back) for i, o in enumerate(rest[1:k])]
    gap = p.wall
    while s.closest(between(gap + 0.01)[-1:], last) >= p.step_room and s.closest(between(gap + 0.01), hinges[2:]) >= 0:
        gap += 0.01
    line = [first, *between(gap), *last]

    twelve = move(twelve, 0, s.closest(twelve, line) / 2)

    # Finger cutouts along both sides of the shaft.
    x1, y = neck + p.finger_end, (solid(tool).bounds[1] + solid(tool).bounds[3]) / 2
    x0, x2 = solid(bare[-1]).bounds[2] + p.wall, solid(metric[-1]).bounds[2] + p.wall
    xm, label = first.bounds[2] + p.wall, first.bounds[1] - p.label_gap
    neck_label = min(t.bounds[1] for t in line[1:] if t.bounds[0] < x1 + 1) - p.label_gap
    cuts = [Thing("finger cutout, behind the shaft", box(x0, y, x1, label)),
            Thing("finger cutout, behind the neck", box(xm, y, x1, neck_label)),
            Thing("finger cutout, in front of it", box(x2, solid(disk).bounds[3] + p.wall, x1, y))]

    things = [*front, tool, *twelve, *big, *bare, *line, extender]
    return Layout(things, [*hinges, clasp], cuts, {
        "shaft to the sockets behind it": s.closest(bare, [tool]), "between the hinges": gap - p.wall,
        "12-points to that row": s.closest(twelve, line), "ratchet to the block": s.closest([tool], block),
        "fingers behind the shaft": label - shaft[3], "behind the neck": neck_label - shaft[3], "in front of it": shaft[1] - solid(cuts[-1]).bounds[1]})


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
