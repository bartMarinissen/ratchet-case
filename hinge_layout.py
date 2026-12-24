"""Plan-view layout for the case with hinges and a clasp; the box size follows.

    uv run --group plan hinge_layout.py                      # the agreed layout
    uv run --group plan hinge_layout.py --hinge-depth 8.8 --out try    # try something

Writes OUT.png and OUT.csv (all positions) and prints the size, what sets the
depth, and any pair that is too close. Every field of Plan is an option.

Only a plan in 2D: layout.py still makes the 3D voids, for the earlier
rectangular case. HINGE_LAYOUT.md explains the choices made here.

X to the right, Y to the back, from the front left outside corner of the case.
The rows are stacked from the front: each is dropped onto the ones before it
until something is as close as allowed. So sizes in inventory.py, and all
fields of Plan, can change freely and the box grows or shrinks to fit.
"""
import argparse
import csv
from collections.abc import Sequence
from dataclasses import dataclass, fields, replace
from functools import lru_cache
from math import cos, radians, sin
from pathlib import Path
from typing import Any

from shapely import affinity
from shapely.geometry import Point, Polygon, box
from shapely.ops import unary_union

import inventory as inv
import parts
from layout import CLR, LABEL_GAP, SHAFT_EXTRA, TEXT, WALL, pack, socket_text

LABEL_ROOM = 3.45   # height kept for the front labels
TOL = 2e-3


@dataclass(frozen=True)
class Plan:
    edge: float = 2.0           # outer wall at the front, where only labels come close
    side_edge: float = 2.3      # the same at the sides: the lid's rim and the chamfer of a pocket
    back_edge: float = 6.0      # the same at the back: the bevels that let the lid open take 4 mm off there
    twelve_edge: float = 6.3    # the same behind the 12-points: their pockets have that chamfer too
    hinge_width: float = 16.55  # of the room for the ears in the lid
    hinge_depth: float = 8.25   # from the back of the case; more makes the box deeper
    hinge_offset: float = 8.0   # side hinges, from the ends of the case
    clasp_width: float = 58.0   # of the recess, 50, and 4 mm of solid wall on each side of it
    clasp_depth: float = 7.0    # of the recess where labels are, at the top of the bottom half
    corner_label: float = 1.5   # the last imperial label goes this far left, out of the round corner
    metric_raise: float = 2.0   # 15 to 10 mm, up from as low as they can go
    metric_low: int = 6         # this many metric sockets are aligned at the bottom
    twelve_gap: float = 2.0     # between the 12-points
    twelve_tilt: float = 3.0    # degrees their line drops to the right, so 3/8 needs less depth
    finger_width: float = 35.0
    top_row: str = "front"      # extender in "front" of the middle hinge, or "between" two hinges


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


# ---------------------------------------------------------------- spacing
def slack(a: Thing, b: Thing) -> float:
    """Room left between two things beyond the minimum; negative is too close."""
    p, q = a.bounds, b.bounds
    apart = max(p[0] - q[2], q[0] - p[2], p[1] - q[3], q[1] - p[3])
    if apart > WALL:
        return apart - WALL
    return min(float(s.distance(t)) - (LABEL_GAP if s is a.label or t is b.label else WALL)
               for s in (a.void, a.label) if s is not None
               for t in (b.void, b.label) if t is not None)


def slide(group: Sequence[Thing], fixed: Sequence[Thing], start: float, end: float) -> float:
    """Move the group in Y from start toward end; return where it has to stop."""
    def room(y: float) -> float:
        return min((slack(g.at(0, y), f) for g in group for f in fixed), default=1e9)
    way = 1 if end > start else -1
    assert room(start) > -TOL, "starts too close"
    y = start
    while y != end:
        step = min(max(room(y), 0.05), abs(end - y))
        ahead = end if step == abs(end - y) else y + way * step
        if room(ahead) < -TOL:
            for _ in range(12):
                mid = (y + ahead) / 2
                y, ahead = (mid, ahead) if room(mid) >= -TOL else (y, mid)
            return y
        y = ahead
    return y


def drop(group: Sequence[Thing], onto: Sequence[Thing]) -> list[Thing]:
    high = max(f.bounds[3] for f in onto) + WALL - min(g.bounds[1] for g in group)
    y = slide(group, onto, high, high - 60)
    return [g.at(0, y) for g in group]


# ---------------------------------------------------------------- shapes
packed_row = lru_cache(None)(pack)      # measures every label: slow


@lru_cache(None)
def text_size(text: str) -> tuple[float, float]:
    size = parts.label(text, size=TEXT, depth=0.8).bounding_box().size
    return size.X, size.Y


def label_box(text: str, cx: float, cy: float, turned: bool = False) -> Polygon:
    w, h = text_size(text)[::-1] if turned else text_size(text)
    return box(cx - w / 2, cy - h / 2, cx + w / 2, cy + h / 2)


def socket(s: inv.Socket, x: float, *, top: float | None = None, bottom: float | None = None,
           y: float = 0.0) -> Thing:
    """Socket with its label below, placed by its top, its bottom or its centre."""
    r, text = (s[3] + CLR) / 2, socket_text(s)
    y = top - r if top is not None else bottom + r if bottom is not None else y
    return Thing(f"{s[0]} socket", Point(x, y).buffer(r, 64), text,
                 label_box(text, x, y - r - LABEL_GAP - text_size(text)[1] / 2))


def stepped(x: float, len1: float, dia1: float, len2: float, dia2: float) -> Polygon:
    """Two cylinders end to end along X, from x."""
    return unary_union([box(x, -dia1 / 2, x + len1, dia1 / 2),
                        box(x + len1 - 0.01, -dia2 / 2, x + len1 + len2, dia2 / 2)])


def ratchet(x: float) -> tuple[Thing, float]:
    """The ratchet from x, and where its neck starts."""
    r = inv.RATCHET
    end, half = x + r["length"] + CLR, (r["shaft_dia"] + CLR + SHAFT_EXTRA) / 2
    neck = end - r["neck_end"]
    head = Point(end - (r["head_dia"] + CLR) / 2, 0).buffer((r["head_dia"] + CLR) / 2, 64)
    cone = unary_union([box(neck - 0.01, -half, neck, half), head]).convex_hull
    return Thing("ratchet", unary_union([box(x, -half, neck, half), cone])), neck


# ---------------------------------------------------------------- rows
def imperial_row(p: Plan, width: float, length: float) -> tuple[list[Thing], Thing]:
    """Large to small, filling the width; raised where the clasp is in the way."""
    order = inv.IMPERIAL_6PT[::-1]
    xs, packed = packed_row(tuple(order))
    stretch = (width - packed) / (len(xs) - 1)
    assert stretch >= 0, "the imperial row is longer than the case"
    row = [socket(s, p.side_edge + x + i * stretch, bottom=p.edge + LABEL_ROOM + LABEL_GAP)
           for i, (s, x) in enumerate(zip(order, xs))]
    row[-1] = replace(row[-1], label=affinity.translate(row[-1].label, -p.corner_label, 0))
    mid = length / 2
    clasp = Thing("clasp", box(mid - p.clasp_width / 2, 0, mid + p.clasp_width / 2, p.clasp_depth))
    over = [i for i, t in enumerate(row) if slack(t, clasp) < -TOL]
    if over:
        up = max(p.clasp_depth + LABEL_GAP - row[i].bounds[1] for i in over)
        first, x = over[0], [t.void.centroid.x for t in row if t.void]
        for i in range(over[-1] + 1):   # left of the clasp: a straight line up to it
            part = 1.0 if i >= first else (x[i] - x[0]) / (x[first] - x[0])
            row[i] = row[i].at(0, up * part)
    return row, clasp


def lower_rows(p: Plan, tuck: float) -> tuple[list[Thing], Thing, float, float, float]:
    """Imperial row, ratchet, disk and metric row, with 9 mm and down moved
    `tuck` toward 10 mm. Also the clasp, the case's length, where the ratchet's
    neck starts, and how much more they could be tucked."""
    n = p.metric_low
    xs, width = packed_row(tuple(inv.METRIC_6PT))
    xs, width = [x - tuck * (i >= n) for i, x in enumerate(xs)], width - tuck
    length = width + 2 * p.side_edge
    front, clasp = imperial_row(p, width, length)

    # Ratchet, disk and its label, with equal gaps.
    dia, text = inv.DISC["dia"] + CLR, "driver disk"
    tall = text_size(text)[1]
    gap = (width - inv.RATCHET["length"] - CLR - dia - LABEL_GAP - tall) / 3
    assert gap >= WALL, "no room for ratchet and disk behind each other"
    tool, neck = ratchet(p.side_edge + gap)
    tool, = drop([tool], front)
    right = p.side_edge + width - gap
    disk = Thing(text, Point(right - tall - LABEL_GAP - dia / 2, 0).buffer(dia / 2, 64), text,
                 label_box(text, right - tall / 2, 0, turned=True), turned=True)
    disk, = drop([disk], [*front, tool])

    below = [*front, tool, disk]
    metric = [(s, p.side_edge + x) for s, x in zip(inv.METRIC_6PT, xs)]
    low = drop([socket(s, x, bottom=0) for s, x in metric[:n]], below)
    low = [t.at(0, p.metric_raise) for t in low]
    high = drop([socket(s, x, top=0) for s, x in metric[n:]], below)
    lo, hi = -10.0, 10.0
    for _ in range(18):
        mid = (lo + hi) / 2
        ok = min(slack(a, b.at(-mid, 0)) for a in low for b in high[:2]) >= -TOL / 2
        lo, hi = (mid, hi) if ok else (lo, mid)
    return [*below, *low, *high], clasp, length, neck, lo if low and high else 0.0


def top_row(p: Plan, length: float) -> tuple[list[list[Thing]], list[tuple[Thing, int]], list[float]]:
    """Groups that each keep one height, the labels beside them, and the hinges' centres.

    Side labels are (label, index of its group): they may slip down past a hinge."""
    half = p.hinge_width / 2
    hinges = [p.hinge_offset + half, length / 2, length - p.hinge_offset - half]
    left, mid0 = hinges[0] + half + WALL, hinges[1] - half - WALL
    right = hinges[2] - half - WALL
    e, r = inv.EXTENSION, inv.REDUCER
    thick, ext_len = e["female_len"] + CLR / 2, e["length"] + CLR
    ad_len = r["length"] + CLR

    if p.top_row == "front":        # 12-points | extender past the middle hinge | adapter
        ext_x, ad_x, twelve_x, ad_right = mid0 - thick, right - ad_len, left, True
    elif p.top_row == "between":    # adapter, 12-points | extender
        ext_x, ad_x, twelve_x, ad_right = right - ext_len, left, left + ad_len + p.twelve_gap, False
    else:
        raise ValueError(f"top_row: {p.top_row}")

    # On one line with equal gaps; it turns about the first socket.
    twelve, way, last = [], 0.0, inv.IMPERIAL_12PT[0][3] + CLR
    tilt = radians(p.twelve_tilt)
    for i, s in enumerate(inv.IMPERIAL_12PT):
        d = s[3] + CLR
        way += (last + d) / 2 + p.twelve_gap if i else 0.0
        twelve.append(replace(socket(s, twelve_x + inv.IMPERIAL_12PT[0][3] / 2 + CLR / 2 + way * cos(tilt), y=-way * sin(tilt)),
                              name=f"{s[0]} 12-point"))
        last = d
    extender = Thing("extender", stepped(ext_x, thick, e["female_od"] + CLR,
                                         ext_len - thick, e["shaft_dia"] + CLR))
    adapter = Thing("adapter", stepped(ad_x, r["stud_len"], r["stud_ac"] + CLR,
                                       ad_len - r["stud_len"], r["body_dia"] + CLR))

    def beside(text: str, x0: float, x1: float, to_right: bool) -> Thing:
        off = LABEL_GAP + text_size(text)[0] / 2
        return Thing(f"{text} label", None, text, label_box(text, x1 + off if to_right else x0 - off, 0))
    labels = [(beside("extender", ext_x, ext_x + ext_len, True), 1),
              (beside("adapter", ad_x, ad_x + ad_len, ad_right), 2)]
    return [twelve, [extender], [adapter]], labels, hinges


def build(p: Plan) -> tuple[list[Thing], list[Thing], Polygon, float, float, dict[str, float]]:
    """Voids with labels, hinges and clasp, finger cutout, length, depth, and
    the depth each thing at the back needs."""
    tuck = 0.0
    for i in range(10):
        rows, clasp, length, neck, more = lower_rows(p, tuck)
        # The clasp moves with the length, so a socket can flip between raised and
        # not, and this never settles: then stop where the sockets have room to spare.
        if abs(more) < 2 * TOL or (i >= 4 and more > 0):
            break
        tuck += more
    metric = rows[-len(inv.METRIC_6PT):]
    front = rows[:len(inv.IMPERIAL_6PT)]

    # Back row: as far forward as it goes, then see what depth that needs.
    groups, side, centres = top_row(p, length)
    low = [drop(g, metric) for g in groups]
    low += [drop([t], metric) for t, _ in side]
    half = p.hinge_width / 2
    flat = [Thing("hinge", box(c - half, 0, c + half, p.hinge_depth)) for c in centres]
    needs = {}
    for g in low:
        tops = [max(t.bounds[3] for t in g) + (p.twelve_edge if g is low[0] else p.back_edge)]
        for h in flat:      # only a hinge right behind the group can push the back out
            if any(h.bounds[0] - WALL < t.bounds[2] - TOL and t.bounds[0] < h.bounds[2] + WALL - TOL
                   for t in g):
                tops.append(drop([h], g)[0].bounds[3])
        needs[g[0].name if len(g) == 1 else "12-points"] = max(tops)
    depth = max(needs.values())
    hinges = [h.at(0, depth - p.hinge_depth) for h in flat]

    # Then everything as far back as it goes; the 12-points no further than the adapter's axis.
    def back(g: list[Thing], limit: float = 1e9) -> list[Thing]:
        up = min(depth - (p.twelve_edge if g is low[0] else p.back_edge) - max(t.bounds[3] for t in g), limit)
        y = slide(g, hinges, 0.0, up) if up > 0 else 0.0
        return [t.at(0, y) for t in g]

    def axis(t: Thing) -> float:
        assert t.void is not None
        return float(t.void.bounds[1] + t.void.bounds[3]) / 2
    extender, adapter = back(low[1])[0], back(low[2])[0]
    twelve = back(low[0], max(0.0, axis(adapter) - axis(low[0][0])))
    done = [extender, adapter]
    for (t, of), lowest in zip(side, low[3:]):   # labels: level with their part
        text = back(lowest, max(0.0, axis(done[of - 1]) - (lowest[0].bounds[1] + lowest[0].bounds[3]) / 2))
        done[of - 1] = replace(done[of - 1], text=t.text, label=text[0].label)

    x0, x1 = neck - p.finger_width, neck
    def near(s: Polygon | None) -> bool:
        return s is not None and s.bounds[2] > x0 - WALL and s.bounds[0] < x1 + WALL
    cut = box(x0, max(t.void.bounds[3] for t in front if t.void and near(t.void)) + WALL, x1,
              min([t.label.bounds[1] - LABEL_GAP for t in metric if t.label and near(t.label)] +
                  [t.void.bounds[1] - WALL for t in metric if t.void and near(t.void)]))
    return [*rows, *twelve, *done], [*hinges, clasp], cut, length, depth, needs


# ---------------------------------------------------------------- output
def problems(p: Plan, things: Sequence[Thing], hardware: Sequence[Thing],
             length: float, depth: float) -> list[str]:
    every = [*things, *hardware]
    bad = [f"{a.name} <-> {b.name}: {-slack(a, b):.2f} mm too close"
           for i, a in enumerate(every) for b in every[i + 1:] if slack(a, b) < -3 * TOL]
    room = box(p.side_edge, p.edge, length - p.side_edge, depth - p.back_edge).buffer(3 * TOL)
    return bad + [f"{t.name}: outside the case" for t in things
                  if not all(room.covers(s) for s in (t.void, t.label) if s is not None)]


def write_csv(path: Path, things: Sequence[Thing], hardware: Sequence[Thing], cut: Polygon) -> None:
    with path.open("w", newline="") as f:
        out = csv.writer(f, lineterminator="\n")
        out.writerow(["name", "x_min", "x_max", "y_min", "y_max", "label", "label_x", "label_y"])
        for t in [*things, *hardware, Thing("finger cutout", cut)]:
            assert t.void is not None
            b = t.void.bounds
            row = [t.name, *(f"{v:.2f}" for v in (b[0], b[2], b[1], b[3])), t.text]
            if t.label is not None:
                q = t.label.bounds
                row += [f"{(q[0] + q[2]) / 2:.2f}", f"{(q[1] + q[3]) / 2:.2f}"]
            out.writerow(row + [""] * (8 - len(row)))


def write_png(path: Path, things: Sequence[Thing], hardware: Sequence[Thing], cut: Polygon,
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
    draw(cut, "#cfd8dc", "#78909c", ls="--")
    for t in [*hardware, *things]:
        draw(t.void, *(("#ef8a3c", "#a34f0c") if t in hardware else ("#4a7fc1", "#1f4a80")))
        if t.label is not None:
            path_ = TextPath((0, 0), t.text, size=6, prop=font)
            move = Affine2D().rotate_deg(90 if t.turned else 0)
            b, q = path_.transformed(move).get_extents(), t.label.bounds
            move = (move.translate(-b.x0, -b.y0)
                    .scale((q[2] - q[0]) / b.width, (q[3] - q[1]) / b.height).translate(q[0], q[1]))
            ax.add_patch(PathPatch(path_, transform=move + ax.transData, fc="#111", lw=0))
    ax.text(cut.centroid.x, cut.bounds[3] - 3, "finger cutout", ha="center", va="center",
            fontsize=9, color="#455a64")
    ax.set_title(f"{length:.1f} × {depth:.1f} mm outside", loc="left", x=0.02, fontsize=14)
    ax.set(xlim=(-3, length + 3), ylim=(-2, depth + 1), aspect="equal")
    ax.axis("off")
    fig.tight_layout(pad=0.6)
    fig.savefig(path, dpi=150)


def main() -> None:
    ap = argparse.ArgumentParser(description=(__doc__ or "").splitlines()[0])
    for f in fields(Plan):
        ap.add_argument("--" + f.name.replace("_", "-"), type=type(f.default), default=f.default,
                        help=f"default {f.default}")
    ap.add_argument("--out", default="hinge_layout", help="name of the .png and .csv, default hinge_layout")
    args = vars(ap.parse_args())
    out = Path(__file__).parent / args.pop("out")
    p = Plan(**args)
    things, hardware, cut, length, depth, needs = build(p)
    print(f"outside {length:.1f} x {depth:.1f} mm")
    print("depth needed by: " + ", ".join(
        f"{k} {v:.1f}" for k, v in sorted(needs.items(), key=lambda kv: -kv[1])))
    bad = problems(p, things, hardware, length, depth)
    print(*bad, f"{len(bad)} problem(s)", sep="\n")
    write_csv(out.with_suffix(".csv"), things, hardware, cut)
    write_png(out.with_suffix(".png"), things, hardware, cut, length, depth)


if __name__ == "__main__":
    main()
