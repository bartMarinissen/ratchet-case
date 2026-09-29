"""Place every tool's negative and export the combined negative model.

Plan view: ratchet along X at y = 0, head at +X, handle toward -X.
  +Y (above):  12-points / extension / reducer row, then imperial row
  -Y (below):  metric row
  +X end:      disc standing on edge, past the ratchet head
Rows are centred on the ratchet's midpoint and packed with WALL gaps, except
the inner +Y row, which runs along the shaft only, WALL from it. The 6-point
rows line up on their outer edge rather than their centre line.

Heights: the parting plane between the two halves of the box is the axis of
the ratchet shaft (PART_Z). Round parts lying flat (extension, reducer) put
their axis on it too. Standing parts (sockets, disc) stick up GRAB above it
so they can be grabbed, but never sink below the floor (the ratchet stud).
"""
from collections.abc import Sequence
from pathlib import Path

from build123d import Part, Pos, export_step, export_stl

import inventory as inv
import parts

Placed = tuple[str, Part]

CLR = 0.5   # added to every void diameter/length (0.25 per side)
WALL = 2.0  # minimum material between neighbouring voids
GRAB = 10.0  # how far standing parts' voids reach above the parting plane

PART_Z = parts.ratchet_axis_z(inv.RATCHET, clr=CLR)  # ratchet's z = 0 is the floor


# ---------------------------------------------------------------- heights
def on_parting(part: Part) -> Part:
    """Round part lying flat (axis at half its height): axis on the parting plane."""
    return Pos(0, 0, PART_Z - part.bounding_box().size.Z / 2) * part


def standing(part: Part) -> Part:
    """Standing part: top GRAB above the parting plane, but not below the floor."""
    return Pos(0, 0, max(0.0, PART_Z + GRAB - part.bounding_box().size.Z)) * part


# ---------------------------------------------------------------- build
def build_socket(entry: inv.Socket, points: int) -> Placed:
    label, nominal, h, od = entry
    return f"{label} {points}pt", standing(parts.socket(od, nominal, points, h, clr=CLR))


def at(part: Part, x: float, y: float) -> Part:
    """Move part so its plan bounding-box centre is at (x, y)."""
    c = part.bounding_box().center()
    return Pos(x - c.X, y - c.Y, 0) * part


def pack_row(items: Sequence[Placed], y: float, x_center: float = 0.0) -> list[Placed]:
    """Place items left to right (-X to +X), WALL apart, centred on x_center."""
    widths = [p.bounding_box().size.X for _, p in items]
    x = x_center - (sum(widths) + WALL * (len(items) - 1)) / 2
    placed: list[Placed] = []
    for (name, p), w in zip(items, widths):
        placed.append((name, at(p, x + w / 2, y)))
        x += w + WALL
    return placed


def spread_groups(
    groups: Sequence[Sequence[Placed]], y: float, x0: float, x1: float
) -> list[Placed]:
    """Place groups across [x0, x1] with equal gaps between them.

    Items inside a group are packed WALL apart; the first group starts at x0
    and the last ends at x1.
    """
    lengths = [
        sum(p.bounding_box().size.X for _, p in g) + WALL * (len(g) - 1) for g in groups
    ]
    gap = (x1 - x0 - sum(lengths)) / (len(groups) - 1)
    assert gap >= WALL, f"groups don't fit in span (gap {gap:.1f} mm)"
    placed: list[Placed] = []
    x = x0
    for g, length in zip(groups, lengths):
        placed += pack_row(g, y, x + length / 2)
        x += length + gap
    return placed


def next_row_y(edge: float, items: Sequence[Placed], side: int) -> tuple[float, float]:
    """Centre y for a row beside `edge` (side +1 above, -1 below); returns (y, new_edge)."""
    half = max(p.bounding_box().size.Y for _, p in items) / 2
    y = edge + side * (WALL + half)
    return y, y + side * half


def align_outer(items: Sequence[Placed], outer: float, side: int) -> list[Placed]:
    """Move each item in Y so its outer edge (side +1: max Y, -1: min Y) is at `outer`."""
    moved: list[Placed] = []
    for n, p in items:
        bb = p.bounding_box()
        moved.append((n, Pos(0, outer - (bb.max.Y if side > 0 else bb.min.Y), 0) * p))
    return moved


def slide_in(
    items: Sequence[Placed], obstacles: Sequence[Part], side: int
) -> list[Placed]:
    """Move a row (side +1 above, -1 below y = 0) toward y = 0 as one piece,
    until one of its items is WALL from one of the obstacles."""
    near = min(abs(p.bounding_box().max.Y if side < 0 else p.bounding_box().min.Y)
               for _, p in items)
    obbs = [o.bounding_box() for o in obstacles]

    def clear(dy: float) -> bool:
        for _, p in items:
            q = Pos(0, -side * dy, 0) * p
            bb = q.bounding_box()
            for o, ob in zip(obstacles, obbs):
                if bb.min.X - ob.max.X > WALL or ob.min.X - bb.max.X > WALL:
                    continue
                if q.distance_to(o) < WALL:
                    return False
        return True

    lo, hi = 0.0, near       # clear at lo; at hi the row reaches y = 0
    assert clear(lo)
    while hi - lo > 0.01:
        mid = (lo + hi) / 2
        lo, hi = (mid, hi) if clear(mid) else (lo, mid)
    return [(n, Pos(0, -side * lo, 0) * p) for n, p in items]


def build_layout() -> list[Placed]:
    ratchet = at(parts.ratchet(inv.RATCHET, clr=CLR), 0, 0)
    rbb = ratchet.bounding_box()
    placed = [("ratchet", ratchet)]

    # Inner row: three groups spread evenly along the shaft, from the handle
    # end to WALL short of where the neck starts widening, on one centre line
    # WALL from the shaft (so the reducer is coaxial with the extension).
    inner_groups: list[list[Placed]] = [
        [build_socket(s, 12) for s in inv.IMPERIAL_12PT],
        [("extension", on_parting(parts.extension(inv.EXTENSION, clr=CLR)))],
        [("reducer", on_parting(parts.reducer(inv.REDUCER, clr=CLR)))],
    ]
    imperial = [build_socket(s, 6) for s in inv.IMPERIAL_6PT]
    metric = [build_socket(s, 6) for s in inv.METRIC_6PT]

    shaft_edge = (inv.RATCHET["shaft_dia"] + CLR) / 2
    x_neck = rbb.max.X - CLR / 2 - inv.RATCHET["neck_end"]
    y, edge = next_row_y(shaft_edge, sum(inner_groups, []), +1)
    placed += spread_groups(inner_groups, y, rbb.min.X, x_neck - WALL)
    # 6-point rows line up on their outer edge (the box wall), leaving room
    # for labels on the inner side of the smaller sockets.
    y, edge = next_row_y(edge, imperial, +1)
    placed += align_outer(pack_row(imperial, y), edge, +1)

    d = standing(parts.disc(inv.DISC, clr=CLR))
    disc = at(d, rbb.max.X + WALL + d.bounding_box().size.X / 2, 0)
    placed.append(("disc", disc))

    # Metric row: start clear of the head, then slide in as far as WALL from
    # the ratchet and disc allows.
    y, edge = next_row_y(rbb.min.Y, metric, -1)
    placed += slide_in(align_outer(pack_row(metric, y), edge, -1), [ratchet, disc], -1)
    return placed


# ---------------------------------------------------------------- checks
def gap_report(placed: Sequence[Placed]) -> list[tuple[str, str, float]]:
    """Pairs of voids closer than WALL (bounding-box prefilter, then exact)."""
    bad: list[tuple[str, str, float]] = []
    for i, (na, a) in enumerate(placed):
        ba = a.bounding_box()
        for nb, b in placed[i + 1:]:
            bb = b.bounding_box()
            if (bb.min.X - ba.max.X > WALL or ba.min.X - bb.max.X > WALL or
                    bb.min.Y - ba.max.Y > WALL or ba.min.Y - bb.max.Y > WALL):
                continue
            dist = a.distance_to(b)
            if dist < WALL - 1e-3:
                bad.append((na, nb, dist))
    return bad


if __name__ == "__main__":
    placed = build_layout()

    bad = gap_report(placed)
    for na, nb, dist in bad:
        print(f"GAP  {na} <-> {nb}: {dist:.2f} mm")
    print(f"gap check: {len(bad)} pair(s) under {WALL} mm")

    solids = [p for _, p in placed]
    negative = solids[0].fuse(*solids[1:]).clean()
    bb = negative.bounding_box()
    print(f"parts: {len(placed)}   valid: {negative.is_valid}")
    print(f"extent X {bb.size.X:.1f}  Y {bb.size.Y:.1f}  Z {bb.min.Z:.1f} to {bb.max.Z:.1f}")
    print(f"parting plane z {PART_Z:.2f}: {PART_Z - bb.min.Z:.1f} below, "
          f"{bb.max.Z - PART_Z:.1f} above")

    out = Path(__file__).parent
    export_step(negative, out / "negative.step")
    export_stl(negative, out / "negative.stl", tolerance=0.05, angular_tolerance=0.2)
