"""Layout for a case of 2 x 6 gridfinity cells: 83.5 x 251.5 mm outside, nothing stacked.

    uv run --group plan grid_layout.py                      # the layout
    uv run --group plan grid_layout.py --wall 1.4 --out try     # try something

Writes OUT.png and OUT.csv (all positions), and prints how much room is left and anything
that is too close. Every field of GridPlan is an option. GRID_LAYOUT.md explains the choices.

The size is given, and what counts is the room that is left.
X to the right, Y to the back, from the front left outside corner of the case.
"""
import argparse
import csv
from collections.abc import Sequence
from dataclasses import dataclass, fields, replace
from functools import lru_cache
from math import sqrt
from pathlib import Path
from typing import Any

from shapely import affinity
from shapely.geometry import Point, Polygon, box
from shapely.ops import unary_union

import inventory as inv
import parts
from layout import CLR, SHAFT_EXTRA, TEXT, socket_text

TOL = 6e-3
CELL = 42.0     # gridfinity


@dataclass(frozen=True)
class GridPlan:
    """Settings in mm."""
    cells_x: int = 6
    cells_y: int = 2
    wall: float = 1.5           # least material between voids
    label_gap: float = 0.47     # around labels; with more, the imperial sockets do not fit in a row
    name_gap: float = 1.5       # between the extender and the label behind it
    disk_name_gap: float = 1.0  # the same for the disk: 15/32 and 1/2 are close behind it
    adapter_room: float = 0.5   # extra between it and the ratchet's head, for a thicker wall in the lid
    adapter_down: float = 3.0   # its label is this much in front of its middle
    text: float = 4.0           # font size
    edge: float = 2.8           # from the voids to the outside: the ledge of 1.2 mm, and 1.6 mm
    label_edge: float = 1.7     # from the front labels to the outside
    back_edge: float = 5.5      # the bevels take 4 mm off there
    # Extra for the walls that the lid has there. More at the back, and walls get thin between 13/32 and 7/16.
    back_room: float = 0.5      # to the bevels
    hinge_room: float = 1.1     # to the hinges
    chamfer_room: float = 0.5   # extra to both for the four largest, so that their chamfers in the lid stay whole
    hinge_width: float = 16.55  # of the room for the ears in the lid
    hinge_depth: float = 8.25   # from the back of the case
    hinge_offset: float = 8.0   # side hinges, from the ends of the case
    clasp_width: float = 58.0   # of the recess, 50, and 4 mm of solid wall on each side of it
    clasp_depth: float = 7.0    # of the recess where labels are, at the top of the bottom half
    ratchet_x: float = 2.8      # left end of the ratchet
    metric_big: int = 7         # this many metric sockets lie along the ratchet's shaft, the others in a block
    columns: int = 4            # of that block
    pitch: float = 13.7         # of those columns
    block_room: float = 0.7     # extra in front of the metric block: its last label is in the rounded corner
    twelve_gap: float = 2.0     # between the 12-points
    imperial_pairs: int = 5     # this many columns of two imperial sockets, left of the largest ones
    stack_room: float = 0.65    # extra between the shaft and those
    disk_room: float = 0.4      # extra between shaft and disk, for a thicker wall in the lid
    cut_room: float = 2.1       # extra in front of and behind the finger cutout, for round rims
    middle_hinge: float = 0.0   # moved this far to the right

    @property
    def length(self) -> float:
        return self.cells_x * CELL - 0.5

    @property
    def depth(self) -> float:
        return self.cells_y * CELL - 0.5


@dataclass(frozen=True)
class Thing:
    """A void, hinge or clasp, or a label on its own (then void is None)."""
    name: str
    void: Polygon | None
    text: str = ""
    label: Polygon | None = None
    turned: bool = False

    def at(self, dx: float, dy: float) -> "Thing":
        return replace(self, void=self.void and affinity.translate(self.void, dx, dy),
                       label=self.label and affinity.translate(self.label, dx, dy))

    @property
    def bounds(self) -> tuple[float, float, float, float]:
        b = [s.bounds for s in (self.void, self.label) if s is not None]
        return (min(x[0] for x in b), min(x[1] for x in b),
                max(x[2] for x in b), max(x[3] for x in b))


# ---------------------------------------------------------------- shapes
@lru_cache(None)
def text_size(text: str) -> tuple[float, float]:
    size = parts.label(text, size=TEXT, depth=0.8).bounding_box().size
    return size.X, size.Y


def stepped(x: float, len1: float, dia1: float, len2: float, dia2: float) -> Polygon:
    """Two cylinders end to end along X, from x."""
    return unary_union([box(x, -dia1 / 2, x + len1, dia1 / 2),
                        box(x + len1 - 0.01, -dia2 / 2, x + len1 + len2, dia2 / 2)])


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

    def upright(self, s: inv.Socket, x: float, r: float) -> Thing:
        """Socket on y = 0 with its label upright right of it, next to a column with radius r."""
        text = socket_text(s)
        h, w = self.size(text)
        x0 = x + r + self.p.label_gap
        return Thing(f"{s[0]} socket", Point(x, 0).buffer((s[3] + CLR) / 2, 64), text,
                     box(x0, -h / 2, x0 + w, h / 2), turned=True)

    def labelled(self, t: Thing, text: str, x: float, y: float) -> Thing:
        """With this label around (x, y)."""
        w, h = self.size(text)
        return replace(t, text=text, label=box(x - w / 2, y - h / 2, x + w / 2, y + h / 2))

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
    """Lying as before, on y = 0, and where its neck starts. The shaft's void is a bit wider next to its neck."""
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
    behind = [Thing(t.name, box(t.bounds[0], t.bounds[1] - p.hinge_room, t.bounds[2], p.depth)) for t in hinges]
    behind.append(Thing("rear edge", box(0, back + p.wall - p.back_room, p.length, p.depth)))

    def to_the_back(t: Thing) -> Thing:
        """Between the hinges that is further than below them."""
        t = t.at(0, back - 25 - t.bounds[3])
        return t.at(0, s.up([t], behind))

    def behind_of(b: tuple[float, float, float, float], gap: float) -> tuple[float, float]:
        """Middle of a label behind something with these bounds."""
        return (b[0] + b[2]) / 2, b[3] + gap + s.size("d")[1] / 2

    # In front the large metric sockets, in line along the shaft, which takes them over the clasp.
    large, small = inv.METRIC_6PT[:p.metric_big], inv.METRIC_6PT[p.metric_big:]
    low = p.label_edge + max(s.size(socket_text(o))[1] for o in inv.METRIC_6PT) + p.label_gap
    metric = [s.socket(m, left + x, top=low + large[0][3] + CLR) for m, x in zip(large, s.pack(large))]

    # The small ones in a block in the corner, the smallest in front.
    block: list[Thing] = []
    for i in reversed(range(0, len(small), p.columns)):
        row = [s.socket(m, right - (small[p.columns - 1][3] + CLR) / 2 - (p.columns - 1 - j) * p.pitch, bottom=low + p.block_room)
               for j, m in enumerate(small[i:i + p.columns])]
        block += s.down(row, block) if block else row

    tool, neck = ratchet(p)
    tool, = s.down([tool], [*metric, *block])

    # In front of the ratchet's neck: the adapter on its end, next to the head, with its label below the head.
    ra = (inv.REDUCER["body_dia"] + CLR) / 2
    adapter = Thing("adapter", Point(min(t.bounds[0] for t in block) - p.wall - ra, p.edge + ra).buffer(ra, 64))
    while s.slack(adapter, tool) < p.adapter_room or solid(adapter).centroid.x > tool.bounds[2] - inv.RATCHET["head_dia"] / 2:
        adapter = adapter.at(-0.05, 0)
        assert adapter.bounds[0] > neck, "no room for the adapter"
    w = s.size("adapter")[0]
    adapter = s.labelled(adapter, "adapter", solid(adapter).bounds[2] + p.label_gap + w / 2, solid(adapter).centroid.y - p.adapter_down)

    shaft = solid(tool).intersection(box(0, 0, neck - 9, p.depth)).bounds

    # The imperial sockets with upright labels, in columns of two that increase to the right, the larger one in
    # front. Those in front line up along the shaft, a bit away from it: walls in the lid get thin there. All
    # columns have the same gap between the two, as wide as possible, so that they taper to the left.
    order, n = inv.IMPERIAL_6PT, 2 * p.imperial_pairs
    line = shaft[3] + p.wall + p.stack_room
    front: list[Thing] = []
    big: list[Thing] = []
    x = left
    for far, near in zip(order[:n:2], order[1:n:2]):
        r = (max(far[3], near[3]) + CLR) / 2
        front.append(s.upright(near, x + r, r).at(0, line + (near[3] + CLR) / 2))
        big.append(s.upright(far, x + r, r).at(0, line + near[3] + CLR + p.wall + (far[3] + CLR) / 2))
        x = max(front[-1].bounds[2], big[-1].bounds[2]) + p.label_gap
    room_s = s.up(big, behind)
    big = move(big, 0, room_s)

    # The largest with their centres on a slanted line, with equal gaps up to the extender. It starts in the middle
    # between 13/32 and 7/16, between their labels, and rises as far as the hinges and the back let it.
    e = inv.EXTENSION
    first, *rest = order[n:]
    r, start = (first[3] + CLR) / 2, (solid(front[-1]).centroid.y + solid(big[-1]).centroid.y) / 2
    last = [s.upright(first, x + r, r).at(0, start)]
    while s.closest(move(last, -0.01, 0), [*front, *big]) >= 0:
        last = move(last, -0.01, 0)
    x = last[0].bounds[2] + p.label_gap
    free = right - e["length"] - CLR - x - sum(o[3] + CLR + s.size(socket_text(o))[1] + 2 * p.label_gap for o in rest)
    assert free > 0, "the imperial row is too long"
    for o in rest:
        r, x = (o[3] + CLR) / 2, x + free / (len(rest) + 1)
        last.append(s.upright(o, x + r, r).at(0, start))
        x = last[-1].bounds[2] + p.label_gap

    def slanted(slope: float) -> list[Thing]:
        return [t.at(0, slope * (solid(t).centroid.x - solid(last[0]).centroid.x)) for t in last]
    low_slope, high_slope = 0.0, 0.5
    for _ in range(20):
        middle = (low_slope + high_slope) / 2
        low_slope, high_slope = (middle, high_slope) if s.closest(slanted(middle), behind) >= p.chamfer_room else (low_slope, middle)
    last = slanted(low_slope)
    big += last

    # The disk on its edge behind the shaft, in front of those, in the middle between the label of 7/16 and the
    # finger cutout, which starts right of 9 mm.
    disk = Thing("driver disk", box(0, line, inv.DISC["dia"] + CLR, line + inv.DISC["thick"] + CLR)).at(neck, p.disk_room)
    while s.closest([disk.at(-0.05, 0)], [*front, *big]) >= 0:
        disk = disk.at(-0.05, 0)
        assert disk.bounds[0] > left, "nothing left of the disk"
    space = solid(metric[-1]).bounds[2] + p.wall - (disk.bounds[0] - p.label_gap)
    disk = disk.at((space - solid(disk).bounds[2] + solid(disk).bounds[0]) / 2 - p.label_gap, 0)
    disk = s.labelled(disk, "driver disk", *behind_of(solid(disk).bounds, p.disk_name_gap))

    # The extender right of those, behind the ratchet's head, with its thick end in front of the right hinge.
    thick, high = e["female_len"] + CLR / 2, e["female_od"] + CLR
    long = e["length"] + CLR
    lying = stepped(0, long - thick, e["shaft_dia"] + CLR, thick, high)
    extender = to_the_back(Thing("extender", lying).at(right - long, 0))
    thin = solid(extender).intersection(box(0, 0, right - thick - 1, p.depth)).bounds
    extender = s.labelled(extender, "extender", *behind_of(thin, p.name_gap))

    # 12-points behind the metric block.
    twelve: list[Thing] = []
    x = right
    for o in inv.IMPERIAL_12PT:
        twelve.insert(0, s.socket(o, x - (o[3] + CLR) / 2, name="12-point"))
        x -= o[3] + CLR + p.twelve_gap
    twelve = s.down(twelve, [*block, tool])
    twelve = move(twelve, 0, s.closest(twelve, [*big, extender]) / 2)

    # Room for fingers on both sides of the shaft, next to the head. grid_case.py rounds its front and
    # rear rims outward.
    x0, x1 = max(solid(metric[-1]).bounds[2], solid(disk).bounds[2]) + p.wall, adapter.bounds[0] - p.wall
    over = box(x0 - p.wall, 0, x1 + p.wall, p.depth)
    cut = Thing("finger cutout", box(x0, p.clasp_depth + p.wall + p.cut_room, x1, min(
        solid(t).intersection(over).bounds[1] for t in last if solid(t).intersects(over)) - p.wall - p.cut_room))

    shaft_front = max(solid(t).bounds[3] for t in metric)
    things = [*metric, *block, adapter, disk, tool, *front, *big, extender, *twelve]
    return Layout(things, [*hinges, clasp], [cut], {
        "large imperial ones to the extender": s.closest(big, [extender]), "rows of the stack": room_s,
        "12-points to what is behind them": s.closest(twelve, [*big, extender]), "ratchet to the block": s.closest([tool], block),
        "slope of the largest": low_slope, "gaps between them": free / (len(rest) + 1), "label of the disk": s.closest([disk], last), "cutout behind the shaft": solid(cut).bounds[3] - shaft[3],
        "in front of it": shaft[1] - solid(cut).bounds[1], "disk to the sockets behind it": s.closest([disk], big),
        "metric row to the shaft": shaft[1] - shaft_front})


def problems(p: GridPlan, l: Layout) -> list[str]:
    s = Space(p)
    every = [*l.things, *l.hardware]
    bad = [f"{a.name} <-> {b.name}: {-gap:.2f} mm too close"
           for i, a in enumerate(every) for b in every[i + 1:] if (gap := s.slack(a, b)) < -TOL]
    bad += [f"{t.name} <-> its own label: {-gap:.2f} mm too close" for t in l.things if t.void is not None and t.label is not None
            and (gap := float(t.void.distance(t.label)) - p.label_gap) < -TOL]

    def room(edge: float) -> Polygon:
        return box(edge, edge, p.length - edge, p.depth - p.back_edge).buffer(TOL)
    bad += [f"{t.name}: outside the case" for t in l.things
            if not room(p.edge).covers(t.void) or (t.label and not room(p.label_edge).covers(t.label))]
    return bad + [f"{t.name} <-> {c.name}: {-gap:.2f} mm too close" for t in every for c in l.cuts
                  if t.name != "ratchet" and (gap := s.slack(t, c)) < -TOL]


# ---------------------------------------------------------------- output
def write_csv(path: Path, things: Sequence[Thing], hardware: Sequence[Thing], cuts: Sequence[Thing]) -> None:
    with path.open("w", newline="") as f:
        out = csv.writer(f, lineterminator="\n")
        out.writerow(["name", "x_min", "x_max", "y_min", "y_max", "label", "label_x", "label_y"])
        for t in [*things, *hardware, *cuts]:
            assert t.void is not None
            b = t.void.bounds
            row = [t.name, *(f"{v:.2f}" for v in (b[0], b[2], b[1], b[3])), t.text]
            if t.label is not None:
                q = t.label.bounds
                row += [f"{(q[0] + q[2]) / 2:.2f}", f"{(q[1] + q[3]) / 2:.2f}"]
            out.writerow(row + [""] * (8 - len(row)))


def write_png(path: Path, things: Sequence[Thing], hardware: Sequence[Thing], cuts: Sequence[Thing],
              length: float, depth: float) -> None:
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    from matplotlib import font_manager
    from matplotlib.font_manager import FontProperties
    from matplotlib.patches import PathPatch, Polygon as Patch
    from matplotlib.textpath import TextPath
    from matplotlib.transforms import Affine2D

    have = set(font_manager.get_font_names())
    font = FontProperties(family=next(
        (f for f in ("Arial", "Liberation Sans") if f in have), "DejaVu Sans"), weight="bold")
    fig, ax = plt.subplots(figsize=(14, 14 * (depth + 8) / (length + 6)))

    def draw(s: Polygon, fill: str, line: str, **more: Any) -> None:
        ax.add_patch(Patch(list(s.exterior.coords), fc=fill, ec=line, **more))
    draw(box(0, 0, length, depth), "#eceff1", "#37474f", lw=1.6)
    for t in cuts:
        assert t.void is not None
        draw(t.void, "#cfd8dc", "#78909c", ls="--")
    for t in [*hardware, *things]:
        draw(t.void, *(("#ef8a3c", "#a34f0c") if t in hardware else ("#4a7fc1", "#1f4a80")))
        if t.label is not None:
            path_ = TextPath((0, 0), t.text, size=6, prop=font)
            move = Affine2D().rotate_deg(90 if t.turned else 0)
            b, q = path_.transformed(move).get_extents(), t.label.bounds
            move = (move.translate(-b.x0, -b.y0)
                    .scale((q[2] - q[0]) / b.width, (q[3] - q[1]) / b.height).translate(q[0], q[1]))
            ax.add_patch(PathPatch(path_, transform=move + ax.transData, fc="#111", lw=0))
    if cuts:
        assert cuts[0].void is not None
        ax.text(cuts[0].void.centroid.x, cuts[0].void.bounds[3] - 3, "finger cutout", ha="center", va="center",
                fontsize=9, color="#455a64")
    ax.set_title(f"{length:.1f} × {depth:.1f} mm outside", loc="left", x=0.02, fontsize=14)
    ax.set(xlim=(-3, length + 3), ylim=(-2, depth + 1), aspect="equal")
    ax.axis("off")
    fig.tight_layout(pad=0.6)
    fig.savefig(path, dpi=150)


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
    write_png(out.with_suffix(".png"), l.things, l.hardware, l.cuts, p.length, p.depth)
    if bad:
        raise SystemExit(1)


if __name__ == "__main__":
    main()
