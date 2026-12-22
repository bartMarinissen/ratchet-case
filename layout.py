"""Place every tool's negative and export the combined negative model.

Plan view: ratchet along X at y = 0, head at +X, handle toward -X. The case
is centred on x = 0; its length W is the length of the metric row.
  top row:     imperial 6-points, spread over the full length
  inner row:   adapter, 12-points, extender, on one centre line
  middle:      ratchet, then the disc lying flat past its head
  bottom row:  metric 6-points, packed WALL apart
The 6-point rows line up on their outer edge (the box wall). Labels sit below
their item, except the extender's, which is to its right.

The row positions are constants, agreed on a to-scale drawing; gap_report()
checks that they leave enough material.

Heights: the parting plane between the two halves of the box is the axis of
the ratchet shaft (PART_Z). Parts lying flat (extender, adapter, disc) are
centred on it. Sockets stick up GRAB above it so they can be grabbed, but
never sink below the floor (the ratchet stud). Layout works with z = 0 at the
floor; the exported files are shifted so the parting plane is z = 0.
"""
from collections.abc import Sequence
from dataclasses import dataclass
from math import sqrt
from pathlib import Path

from build123d import (
    Align, Box, Part, Pos, Rot, chamfer, export_step, export_stl,
)

import inventory as inv
import parts

CLR = 0.5   # added to every void diameter/length (0.25 per side)
WALL = 2.0  # minimum material between neighbouring voids
GRAB = 10.0  # how far the sockets' voids reach above the parting plane

TEXT = 4.5          # label font size, mm (build123d sizes text in mm, not pt)
TEXT_DEPTH = 0.8    # label thickness
TEXT_PROUD = 0.2    # of which this much sticks out above the parting plane
LABEL_GAP = 1.0     # from a label to its own void, and at least to anything else

TOP_Y = 50.3        # outer edge of the imperial row
INNER_Y = 21.3      # centre line of the inner row
DISC_Y = 6.25       # disc centre; leaves room for its label below it
BOTTOM_Y = -30.9    # outer edge of the metric row's voids (labels go below)
EXTENDER_GAP = 9.56  # from the last 12-point to the extender's thick end

FINGER_W = 35.0     # finger cutout across the shaft and extender: length in X
FINGER_H = 37.1     # and in Y
FINGER_CHAMFER = 2.0  # on all its edges
FINGER_DOWN = 15.0  # depth below the parting plane
FINGER_UP = 10.0    # height above the parting plane
SHAFT_EXTRA = 0.5   # extra shaft void diameter between finger cutout and head

PART_Z = parts.ratchet_axis_z(inv.RATCHET, clr=CLR)  # ratchet's z = 0 is the floor


@dataclass
class Item:
    """A void with its label. `box` stands in for the text in distance checks
    (text has too many faces for those to be fast)."""
    name: str
    void: Part
    text: Part | None = None
    box: Part | None = None


# ---------------------------------------------------------------- items
def lying(part: Part) -> Part:
    """Part lying flat: centred in height on the parting plane."""
    return Pos(0, 0, PART_Z - part.bounding_box().size.Z / 2) * part


def standing(part: Part) -> Part:
    """Standing part: top GRAB above the parting plane, but not below the floor."""
    return Pos(0, 0, max(0.0, PART_Z + GRAB - part.bounding_box().size.Z)) * part


def item(name: str, void: Part, x: float, y: float, txt: str = "",
         *, right: bool = False) -> Item:
    """Move void so its plan bounding-box centre is at (x, y), and label it
    below (-Y), or to the right (+X)."""
    c = void.bounding_box().center()
    void = Pos(x - c.X, y - c.Y, 0) * void
    if not txt:
        return Item(name, void)
    bb = void.bounding_box()
    text = parts.label(txt, size=TEXT, depth=TEXT_DEPTH)
    tb = text.bounding_box()
    if right:
        cx, cy = bb.max.X + LABEL_GAP + tb.size.X / 2, y
    else:
        cx, cy = x, bb.min.Y - LABEL_GAP - tb.size.Y / 2
    z = PART_Z + TEXT_PROUD
    return Item(
        name, void,
        Pos(cx - tb.center().X, cy - tb.center().Y, z) * text,
        Pos(cx, cy, z) * Box(tb.size.X, tb.size.Y, TEXT_DEPTH,
                             align=(Align.CENTER, Align.CENTER, Align.MAX)))


def socket_text(s: inv.Socket) -> str:
    """Socket size with its unit (mm or ")."""
    return s[0] if s[0].endswith("mm") else s[0] + '"'


def socket_item(s: inv.Socket, points: int, x: float, y: float) -> Item:
    label, nominal, h, od = s
    void = standing(parts.socket(od, nominal, points, h, clr=CLR))
    return item(f"{label} {points}pt", void, x, y, socket_text(s))


# ---------------------------------------------------------------- rows
def pack(sockets: Sequence[inv.Socket]) -> tuple[list[float], float]:
    """Centre x of each socket in a row that starts at x = 0, and its length.

    The sockets' outer edges line up, voids are WALL apart (true distance)
    and labels at least LABEL_GAP.
    """
    rs = [(od + CLR) / 2 for _, _, _, od in sockets]
    ws = [parts.label(socket_text(s), size=TEXT, depth=TEXT_DEPTH).bounding_box().size.X / 2
          for s in sockets]
    xs = [max(rs[0], ws[0])]
    for i in range(1, len(sockets)):
        void_dx = sqrt((rs[i - 1] + rs[i] + WALL) ** 2 - (rs[i - 1] - rs[i]) ** 2)
        xs.append(xs[-1] + max(void_dx, ws[i - 1] + ws[i] + LABEL_GAP))
    return xs, xs[-1] + max(rs[-1], ws[-1])


def build_layout() -> tuple[list[Item], Part]:
    """All items, and the finger cutout."""
    metric_x, W = pack(inv.METRIC_6PT)
    left = -W / 2
    items: list[Item] = []

    for s, x in zip(inv.METRIC_6PT, metric_x):
        items.append(socket_item(s, 6, left + x, BOTTOM_Y + (s[3] + CLR) / 2))

    # Imperial row: packed, then every step stretched equally to fill W.
    imperial_x, length = pack(inv.IMPERIAL_6PT)
    stretch = (W - length) / (len(imperial_x) - 1)
    assert stretch >= 0
    for i, (s, x) in enumerate(zip(inv.IMPERIAL_6PT, imperial_x)):
        items.append(socket_item(s, 6, left + x + i * stretch, TOP_Y - (s[3] + CLR) / 2))

    # Inner row: adapter (stud toward the handle), 12-points WALL apart,
    # extender (thick end toward the handle).
    adapter = lying(parts.reducer(inv.REDUCER, clr=CLR))
    x = left + adapter.bounding_box().size.X
    items.append(item("adapter", adapter, (left + x) / 2, INNER_Y, "adapter"))
    for s in inv.IMPERIAL_12PT:
        r = (s[3] + CLR) / 2
        items.append(socket_item(s, 12, x + WALL + r, INNER_Y))
        x += WALL + 2 * r
    x += EXTENDER_GAP
    extender = lying(Rot(0, 0, 180) * parts.extension(inv.EXTENSION, clr=CLR))
    items.append(item("extender", extender, x + extender.bounding_box().size.X / 2,
                      INNER_Y, "extender", right=True))

    # Finger cutout: starts where the extender's thick end stops, and reaches
    # to WALL from the metric sockets next to it.
    cut_x = x + inv.EXTENSION["female_len"] + CLR / 2
    cut_y = WALL + max(
        BOTTOM_Y + s[3] + CLR for s, mx in zip(inv.METRIC_6PT, metric_x)
        if cut_x - WALL < left + mx + (s[3] + CLR) / 2
        and left + mx - (s[3] + CLR) / 2 < cut_x + FINGER_W + WALL)
    block = Box(FINGER_W, FINGER_H, FINGER_DOWN + FINGER_UP, align=Align.MIN)
    cut = Pos(cut_x, cut_y, PART_Z - FINGER_DOWN) * chamfer(block.edges(), FINGER_CHAMFER)

    # Ratchet and disc: equal gaps to each other and to both ends of the case.
    disc = lying(parts.disc(inv.DISC, clr=CLR))
    ratchet_len, disc_dia = inv.RATCHET["length"] + CLR, inv.DISC["dia"] + CLR
    gap = (W - ratchet_len - disc_dia) / 3
    ratchet_x = left + gap + ratchet_len / 2
    # The wider shaft starts inside the cutout, so no step shows.
    ratchet = parts.ratchet(inv.RATCHET, clr=CLR, wide_extra=SHAFT_EXTRA,
                            wide_from=cut_x + FINGER_W / 2 - ratchet_x)
    items.append(item("ratchet", ratchet, ratchet_x, 0))
    items.append(item("disc", disc, -left - gap - disc_dia / 2, DISC_Y, "driver disk"))
    return items, cut


# ---------------------------------------------------------------- checks
def gap_report(items: Sequence[Item], cut: Part) -> list[tuple[str, str, float, float]]:
    """Pairs that are too close, as (name, name, distance, minimum): voids
    closer than WALL, or a label closer than LABEL_GAP to anything else
    (bounding-box prefilter, then exact). The finger cutout counts as a void,
    except that it is meant to cross the ratchet and the extender."""
    shapes: list[tuple[str, bool, Part]] = [("finger cutout", False, cut)]
    for it in items:
        shapes.append((it.name, False, it.void))
        if it.box is not None:
            shapes.append((it.name, True, it.box))
    bad: list[tuple[str, str, float, float]] = []
    for i, (na, la, a) in enumerate(shapes):
        ba = a.bounding_box()
        for nb, lb, b in shapes[i + 1:]:
            if na == "finger cutout" and nb in ("ratchet", "extender") and not lb:
                continue
            need = LABEL_GAP if la or lb else WALL
            bb = b.bounding_box()
            if (bb.min.X - ba.max.X > need or ba.min.X - bb.max.X > need or
                    bb.min.Y - ba.max.Y > need or ba.min.Y - bb.max.Y > need):
                continue
            dist = a.distance_to(b)
            if dist < need - 1e-3:
                bad.append((na + " label" * la, nb + " label" * lb, dist, need))
    return bad


if __name__ == "__main__":
    items, cut = build_layout()

    bad = gap_report(items, cut)
    for na, nb, dist, need in bad:
        print(f"GAP  {na} <-> {nb}: {dist:.2f} mm (minimum {need})")
    print(f"gap check: {len(bad)} pair(s) too close")

    cbb = cut.bounding_box()
    print(f"finger cut: x {cbb.min.X:.1f}..{cbb.max.X:.1f}, y {cbb.min.Y:.1f}..{cbb.max.Y:.1f}, "
          f"z {cbb.min.Z - PART_Z:.2f}..{cbb.max.Z - PART_Z:.2f}")
    solids = [it.void for it in items] + [cut]
    to_parting = Pos(0, 0, -PART_Z)   # exports: parting plane at z = 0
    negative = to_parting * solids[0].fuse(*solids[1:]).clean()
    bb = negative.bounding_box()
    print(f"parts: {len(items)}   valid: {negative.is_valid}")
    print(f"extent X {bb.size.X:.1f}  Y {bb.size.Y:.1f}  Z {bb.min.Z:.2f} to {bb.max.Z:.2f}"
          f"  (parting plane z = 0)")

    out = Path(__file__).parent
    export_step(negative, out / "negative.step")
    export_stl(negative, out / "negative.stl", tolerance=0.05, angular_tolerance=0.2)

    labels = [it.text for it in items if it.text is not None]
    text = to_parting * labels[0].fuse(*labels[1:]).clean()
    tbb = text.bounding_box()
    print(f"labels: {len(labels)}   valid: {text.is_valid}   z {tbb.min.Z:.2f} to {tbb.max.Z:.2f}")
    export_step(text, out / "labels.step")
    export_stl(text, out / "labels.stl", tolerance=0.02, angular_tolerance=0.2)
    merged = negative.fuse(text).clean()
    mbb = merged.bounding_box()
    print(f"with labels: X {mbb.size.X:.1f}  Y {mbb.size.Y:.1f}   valid: {merged.is_valid}")
    export_stl(merged, out / "negative_labels.stl", tolerance=0.02, angular_tolerance=0.2)
