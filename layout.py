"""Place every tool's negative and export the combined negative model.

Plan view: ratchet along X at y = 0, head at +X, handle toward -X.
  +Y (above):  12-points / extension / reducer row, then imperial row
  -Y (below):  metric row
  +X end:      disc standing on edge, past the ratchet head
Rows are packed with WALL gaps; each starts well clear and then slides in
toward the ratchet until something is WALL from what is already placed. The
inner +Y row runs along the shaft only; the 6-point rows line up on their
outer edge rather than their centre line.

Labels: during layout each label is a box the size of its text, carried with
its item, so rows keep labels WALL clear too. The text replaces the boxes at
export (text has too many faces for fast distance checks).

Heights: the parting plane between the two halves of the box is the axis of
the ratchet shaft (PART_Z). Round parts lying flat (extension, reducer) put
their axis on it too. Standing parts (sockets, disc) stick up GRAB above it
so they can be grabbed, but never sink below the floor (the ratchet stud).
Layout works with z = 0 at the floor; the exported files are shifted so the
parting plane is z = 0.
"""
from collections.abc import Sequence
from pathlib import Path

from build123d import (
    Align, Box, Part, Pos, Rot, export_step, export_stl, fillet,
)

import inventory as inv
import parts

Placed = tuple[str, Part]

CLR = 0.5   # added to every void diameter/length (0.25 per side)
WALL = 2.0  # minimum material between neighbouring voids
GRAB = 10.0  # how far standing parts' voids reach above the parting plane
TEXT = 3.0          # label font size, mm (build123d sizes text in mm, not pt)
TEXT_DEPTH = 0.8    # label thickness
TEXT_PROUD = 0.2    # of which this much sticks out above the parting plane
LABEL_GAP = 1.0     # from an item's void to its label
LABEL = "label:"    # Shape.label prefix of a label's placeholder box
FINGER_W = 35.0     # finger cutout across the shaft and extension: length in X
FINGER_R = 5.0      # fillet radius on all its edges
FINGER_DX = 8.0     # its centre sits this far toward the head from the extension's
FINGER_DOWN = 15.0  # depth below the parting plane
FINGER_UP = 10.0    # height above the parting plane
FINGER_CLR = 5.0    # clearance from sockets and their labels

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


def label_text(name: str) -> str | None:
    """Label for an item: sockets get their size with units (mm or ")."""
    if name.endswith("pt"):
        size = name.split()[0]
        return size if size.endswith("mm") else size + '"'
    return {"extension": "extender", "reducer": '3/8"\u21921/4"',
            "disc": "driver disk"}.get(name)


def labelled(item: Placed) -> Placed:
    """Attach the item's label box: below it (-Y) centred, or for the disc
    (vertical text) and the extension to its right (+X). Top face on the
    parting plane. Item and box move as one Part (children [void, box])."""
    name, p = item
    txt = label_text(name)
    if txt is None:
        return item
    mode = {"disc": "|", "extension": ">"}.get(name, "v")
    tb = parts.label(txt, size=TEXT, depth=TEXT_DEPTH, vertical=mode == "|").bounding_box()
    bb = p.bounding_box()
    if mode == "v":
        cx, cy = bb.center().X, bb.min.Y - LABEL_GAP - tb.size.Y / 2
    else:
        cx, cy = bb.max.X + LABEL_GAP + tb.size.X / 2, bb.center().Y
    box = Pos(cx, cy, PART_Z + TEXT_PROUD) * Box(tb.size.X, tb.size.Y, TEXT_DEPTH,
                                    align=(Align.CENTER, Align.CENTER, Align.MAX))
    box.label = f"{LABEL}{mode}{txt}"
    return name, Part(children=[p, box])


def void_of(part: Part) -> Part:
    """The void of a placed part, without its label box."""
    for c in part.children:
        if not c.label.startswith(LABEL):
            assert isinstance(c, Part)
            return c
    return part


def build_labels(placed: Sequence[Placed]) -> list[Part]:
    """The label texts, each centred on its box."""
    labels: list[Part] = []
    for _, p in placed:
        for c in p.children:
            if c.label.startswith(LABEL):
                mode, txt = c.label[len(LABEL)], c.label[len(LABEL) + 1:]
                t = parts.label(txt, size=TEXT, depth=TEXT_DEPTH, vertical=mode == "|")
                cb, tb = c.bounding_box().center(), t.bounding_box().center()
                labels.append(Pos(cb.X - tb.X, cb.Y - tb.Y, PART_Z + TEXT_PROUD) * t)
    return labels


def move(part: Part, dx: float, dy: float) -> Part:
    """Move a part in plan. A labelled part is rebuilt from its moved children:
    moving the compound itself leaves its children's coordinates stale."""
    if part.children:
        return Part(children=[Pos(dx, dy, 0) * c for c in part.children])
    return Pos(dx, dy, 0) * part


def at(part: Part, x: float, y: float) -> Part:
    """Move part so its void's plan bounding-box centre is at (x, y)."""
    c = void_of(part).bounding_box().center()
    return move(part, x - c.X, y - c.Y)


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
    and the last ends at x1. If they don't fit, they are packed WALL apart
    ending at x1, and the first group starts before x0.
    """
    lengths = [
        sum(p.bounding_box().size.X for _, p in g) + WALL * (len(g) - 1) for g in groups
    ]
    gap = max(WALL, (x1 - x0 - sum(lengths)) / (len(groups) - 1))
    x0 = x1 - sum(lengths) - gap * (len(groups) - 1)
    placed: list[Placed] = []
    x = x0
    for g, length in zip(groups, lengths):
        placed += pack_row(g, y, x + length / 2)
        x += length + gap
    return placed


def clear_of(edge: float, items: Sequence[Placed], side: int) -> float:
    """A centre y for a row beside `edge` (side +1 above, -1 below) that is
    surely WALL clear of it, labels included; slide_in() closes the gap."""
    return edge + side * (WALL + max(p.bounding_box().size.Y for _, p in items))


def align_outer(items: Sequence[Placed], side: int) -> list[Placed]:
    """Move each item in Y so its void's outer edge (side +1: max Y, -1: min Y)
    lines up with the outermost one."""
    def outer(p: Part) -> float:
        bb = void_of(p).bounding_box()
        return bb.max.Y if side > 0 else bb.min.Y

    edge = side * max(side * outer(p) for _, p in items)
    return [(n, move(p, 0, edge - outer(p))) for n, p in items]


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
            q = move(p, 0, -side * dy)
            bb = q.bounding_box()
            for o, ob in zip(obstacles, obbs):
                if bb.min.X - ob.max.X > WALL or ob.min.X - bb.max.X > WALL:
                    continue
                if q.distance_to(o) < WALL:
                    return False
        return True

    lo, hi = 0.0, near       # clear at lo; at hi the row reaches y = 0
    assert clear(lo)
    while hi - lo > 0.1:
        mid = (lo + hi) / 2
        lo, hi = (mid, hi) if clear(mid) else (lo, mid)
    return [(n, move(p, 0, -side * lo)) for n, p in items]


def build_layout() -> list[Placed]:
    ratchet = at(parts.ratchet(inv.RATCHET, clr=CLR), 0, 0)
    rbb = ratchet.bounding_box()
    d = standing(parts.disc(inv.DISC, clr=CLR))
    disc = labelled(("disc", at(d, rbb.max.X + WALL + d.bounding_box().size.X / 2, 0)))
    placed = [("ratchet", ratchet), disc]

    def items(entries: list[Placed]) -> list[Placed]:
        return [labelled(e) for e in entries]

    inner_groups = [
        items([build_socket(s, 12) for s in inv.IMPERIAL_12PT]),
        items([("reducer", on_parting(parts.reducer(inv.REDUCER, clr=CLR)))]),
        # Extension turned round: thick (female) end toward the handle.
        items([("extension",
                on_parting(Rot(0, 0, 180) * parts.extension(inv.EXTENSION, clr=CLR)))]),
    ]
    imperial = items([build_socket(s, 6) for s in inv.IMPERIAL_6PT])
    metric = items([build_socket(s, 6) for s in inv.METRIC_6PT])

    # Inner row: three groups spread along the shaft, ending WALL short of
    # where the neck starts widening, on one centre line (so the reducer is
    # coaxial with the extension).
    x_neck = rbb.max.X - CLR / 2 - inv.RATCHET["neck_end"]
    y = clear_of(rbb.max.Y, sum(inner_groups, []), +1)
    row = spread_groups(inner_groups, y, rbb.min.X, x_neck - WALL)
    # The reducer's void sits midway between the 12-points' and the extension's.
    vb = {n: void_of(p).bounding_box() for n, p in row}
    mid = (max(b.max.X for n, b in vb.items() if n.endswith("12pt"))
           + vb["extension"].min.X) / 2
    row = [(n, move(p, mid - vb[n].center().X, 0) if n == "reducer" else p)
           for n, p in row]
    inner = slide_in(row, [ratchet], +1)
    placed += inner

    # 6-point rows line up on their outer edge (the box wall), leaving room
    # for labels on the inner side of the smaller sockets.
    top = max(p.bounding_box().max.Y for _, p in placed)
    row = align_outer(pack_row(imperial, clear_of(top, imperial, +1)), +1)
    placed += slide_in(row, [p for _, p in inner], +1)   # the gap check covers the rest

    row = align_outer(pack_row(metric, clear_of(rbb.min.Y, metric, -1)), -1)
    placed += slide_in(row, [ratchet, disc[1]], -1)
    return placed


# ---------------------------------------------------------------- checks
def gap_report(placed: Sequence[Placed]) -> list[tuple[str, str, float]]:
    """Pairs of voids (with their label boxes) closer than WALL
    (bounding-box prefilter, then exact)."""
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


# ---------------------------------------------------------------- finger cut
def finger_cut(placed: Sequence[Placed]) -> Part:
    """Rounded-rectangle cutout across the ratchet shaft and the extension,
    FINGER_DX toward the head from the extension's void centre, to get
    fingers under them; all edges filleted with FINGER_R. In Y it runs
    up to FINGER_CLR from the nearest socket or socket label on either side
    (bounding boxes)."""
    ext = next(void_of(p) for n, p in placed if n == "extension").bounding_box()
    cx = ext.center().X + FINGER_DX
    x0, x1 = cx - FINGER_W / 2 - FINGER_CLR, cx + FINGER_W / 2 + FINGER_CLR
    lo, hi = -1e9, 1e9
    for n, p in placed:
        if not n.endswith("pt"):
            continue
        for c in p.children or [p]:
            b = c.bounding_box()
            if b.max.X <= x0 or b.min.X >= x1:
                continue
            if b.min.Y > 0:
                hi = min(hi, b.min.Y - FINGER_CLR)
            else:
                lo = max(lo, b.max.Y + FINGER_CLR)
    block = Box(FINGER_W, hi - lo, FINGER_DOWN + FINGER_UP,
                align=(Align.CENTER, Align.CENTER, Align.MIN))
    return Pos(cx, (lo + hi) / 2, PART_Z - FINGER_DOWN) * fillet(block.edges(), FINGER_R)


if __name__ == "__main__":
    placed = build_layout()

    bad = gap_report(placed)
    for na, nb, dist in bad:
        print(f"GAP  {na} <-> {nb}: {dist:.2f} mm")
    print(f"gap check: {len(bad)} pair(s) under {WALL} mm")

    cut = finger_cut(placed)
    cbb = cut.bounding_box()
    print(f"finger cut: {cbb.size.X:.1f} x {cbb.size.Y:.1f} (y {cbb.min.Y:.1f}..{cbb.max.Y:.1f}), "
          f"z {cbb.min.Z - PART_Z:.2f}..{cbb.max.Z - PART_Z:.2f}")
    solids = [void_of(p) for _, p in placed] + [cut]
    to_parting = Pos(0, 0, -PART_Z)   # exports: parting plane at z = 0
    negative = to_parting * solids[0].fuse(*solids[1:]).clean()
    bb = negative.bounding_box()
    print(f"parts: {len(placed)}   valid: {negative.is_valid}")
    print(f"extent X {bb.size.X:.1f}  Y {bb.size.Y:.1f}  Z {bb.min.Z:.2f} to {bb.max.Z:.2f}"
          f"  (parting plane z = 0)")

    out = Path(__file__).parent
    export_step(negative, out / "negative.step")
    export_stl(negative, out / "negative.stl", tolerance=0.05, angular_tolerance=0.2)

    labels = build_labels(placed)
    text = to_parting * labels[0].fuse(*labels[1:]).clean()
    tbb = text.bounding_box()
    print(f"labels: {len(labels)}   valid: {text.is_valid}   z {tbb.min.Z:.2f} to {tbb.max.Z:.2f}")
    export_step(text, out / "labels.step")
    export_stl(text, out / "labels.stl", tolerance=0.02, angular_tolerance=0.2)
    merged = negative.fuse(text).clean()
    export_stl(merged, out / "negative_labels.stl", tolerance=0.02, angular_tolerance=0.2)
