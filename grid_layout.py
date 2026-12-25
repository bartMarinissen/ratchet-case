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
    back_edge: float = Plan.back_edge
    hinge_width: float = Plan.hinge_width
    hinge_depth: float = Plan.hinge_depth
    hinge_offset: float = Plan.hinge_offset
    clasp_width: float = Plan.clasp_width
    clasp_depth: float = Plan.clasp_depth
    ratchet_x: float = 2.6      # left end of the ratchet
    front_high: int = 8         # this many imperial sockets lie against the ratchet's shaft
    front_tight: int = 5        # and this many of them as close as they go, to stay clear of the clasp
    metric_low: int = 7         # this many metric sockets are left of the head, the others past it
    columns: int = 4            # past the head
    pitch: float = 14.4         # of those columns, and of the small imperial sockets in front of them
    twelve_gap: float = 4.5     # between the 12-points
    finger_width: float = 20.0  # of the cutout at the ratchet's neck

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


def front_row(p: GridPlan, s: Space) -> list[Thing]:
    """Imperial 6-points, large to small. The first ones line up along the shaft, which takes
    them over the clasp; the others at the front, to leave room for the ratchet's head."""
    order = inv.IMPERIAL_6PT[::-1]
    low = p.label_edge + max(s.size(socket_text(o))[1] for o in order) + p.label_gap
    line = low + order[0][3] + CLR
    xs = [p.edge + x for x in s.pack(order)]
    # The last ones stand at the pitch of the columns past the head, against the right wall.
    # The head is lowest between two of them.
    last, n, m = p.length - p.edge - (order[-1][3] + CLR) / 2, p.front_tight, p.front_high
    xs[m:] = [last - (len(xs) - 1 - i) * p.pitch for i in range(m, len(xs))]
    # Those between, over the clasp, get equal gaps.
    def edge(i: int, side: int) -> float:
        return xs[i] + side * (order[i][3] + CLR) / 2
    gap = (edge(m, -1) - edge(n - 1, 1) - sum(o[3] + CLR for o in order[n:m])) / (m - n + 1)
    assert gap >= p.wall, "the imperial row is longer than the case"
    for i in range(n, m):
        xs[i] = edge(i - 1, 1) + gap + (order[i][3] + CLR) / 2
    return [s.socket(o, x, top=line) if i < p.front_high else s.socket(o, x, bottom=low)
            for i, (o, x) in enumerate(zip(order, xs))]


def build(p: GridPlan) -> Layout:
    s = Space(p)
    left, right = p.edge, p.length - p.edge
    half, mid = p.hinge_width / 2, p.length / 2
    hinges = [Thing("hinge", box(c - half, p.depth - p.hinge_depth, c + half, p.depth))
              for c in (p.hinge_offset + half, mid, p.length - p.hinge_offset - half)]
    clasp = Thing("clasp", box(mid - p.clasp_width / 2, 0, mid + p.clasp_width / 2, p.clasp_depth))
    # A wall that things keep p.wall from, at the back of the case.
    rear = Thing("rear edge", box(0, p.depth - p.back_edge + p.wall, p.length, p.depth))
    behind = [*hinges, rear]

    front = front_row(p, s)
    tool, neck = ratchet(p)
    tool, = s.down([tool], front)

    # Large metric sockets: their labels in one line along the shaft.
    big = [s.socket(m, left + x) for m, x in zip(inv.METRIC_6PT, s.pack(inv.METRIC_6PT[:p.metric_low]))]
    big = s.down(big, [tool])

    # Past the head: 12-points, then the small metric sockets in rows.
    order = inv.IMPERIAL_12PT[::-1]
    twelve: list[Thing] = []
    x = right
    for o in order[::-1]:
        twelve.insert(0, s.socket(o, x - (o[3] + CLR) / 2, name="12-point"))
        x -= o[3] + CLR + p.twelve_gap
    small = inv.METRIC_6PT[p.metric_low:]
    rows = [small[i:i + p.columns] for i in range(0, len(small), p.columns)]
    r = max(o[3] + CLR for o in small) / 2
    at = [right - r - (p.columns - 1 - i) * p.pitch for i in range(p.columns)]
    past = [s.down(twelve, [*front, tool])]
    for row in rows:
        past.append(s.down([s.socket(o, x) for o, x in zip(row, at)], [*past[-1], tool]))
    room = s.up(past[-1], behind)
    past = [move(g, 0, room * (i + 1) / len(past)) for i, g in enumerate(past)]

    # Adapter on its end, beside the last of the large sockets.
    ra = (inv.REDUCER["body_dia"] + CLR) / 2
    adapter = Thing("adapter", Point(solid(big[-1]).bounds[2] + p.wall + 0.05 + ra, 0).buffer(ra, 64))
    adapter, = s.down([adapter], [tool, big[-1]])

    # Extender: thin end behind the last of the large sockets, thick end behind the ratchet's head.
    e = inv.EXTENSION
    thick = e["female_len"] + CLR / 2
    end = min(t.bounds[0] for t in past[-1]) - p.wall
    extender = Thing("extender", stepped(end - e["length"] - CLR, e["length"] + CLR - thick, e["shaft_dia"] + CLR,
                                         thick, e["female_od"] + CLR))
    extender, = s.down([extender], [*big, tool, adapter])
    room_e = s.up([extender], behind)
    # All of that room goes in front of the ratchet's head: the lid's pocket for it is wider at the front.
    tool, extender, big = tool.at(0, room_e), extender.at(0, room_e), move(big, 0, room_e)

    adapter, = s.down([adapter], [tool, big[-1]])
    room_a = s.up([adapter], [extender])
    adapter = adapter.at(0, room_a)      # away from the ratchet: its pocket in the lid is wider at the front

    # Disk on its edge, halfway between two hinges, and between the sockets and the back.
    dia, flat = inv.DISC["dia"] + CLR, inv.DISC["thick"] + CLR
    x = (solid(hinges[0]).bounds[2] + solid(hinges[1]).bounds[0]) / 2
    disk = Thing("driver disk", box(x - dia / 2, 0, x + dia / 2, flat))
    disk, = s.down([disk], big)
    room_d = s.up([disk], behind)
    disk = disk.at(0, room_d / 2)

    # Finger cutout: behind the neck from the adapter on, and in front of it past the raised sockets.
    x0, x1 = solid(adapter).bounds[2] + p.wall, solid(adapter).bounds[2] + p.wall + p.finger_width
    x2 = solid(front[p.front_high - 1]).bounds[2] + p.wall
    y = (solid(tool).bounds[1] + solid(tool).bounds[3]) / 2
    cuts = [Thing("finger cutout, behind the neck", box(x0, y, x1, solid(extender).bounds[1] - p.wall)),
            Thing("finger cutout, in front of it", box(x2, solid(front[-1]).bounds[3] + p.wall, x1, y))]

    things = [*front, tool, *big, *(t for g in past for t in g), extender, adapter, disk]
    return Layout(things, [*hinges, clasp], cuts, {
        "ratchet to extender": room_e, "past the head": room, "around the adapter": room_a, "around the disk": room_d,
        "ratchet to the block": s.closest([tool], [t for g in past for t in g])})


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
