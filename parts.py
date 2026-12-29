"""Negative (void) geometry for each tool, each in its own local frame.

Local frame, all parts:
  z = 0   lowest point of that tool's void
  X       long axis; the end that faces the ratchet head is +X
  plan    roughly centred on the origin (layout.py places by bounding box)

Every void is the tool's own shape at its true height; layout.py lifts each
one to its place relative to the parting plane.

Clearance: `clr` is added to every diameter and length (clr/2 per side) and
above the tool, but never below a surface the tool rests on.
"""
from math import acos, atan2, cos, sin, hypot

from build123d import (
    Align, Circle, Cylinder, Ellipse, FontStyle, Part, Pos, RegularPolygon, Rot, Text,
    extrude, loft,
)

BOTTOM = (Align.CENTER, Align.CENTER, Align.MIN)


# ---------------------------------------------------------------- helpers
def _rod_x(dia: float, x0: float, x1: float, z_axis: float) -> Part:
    """Cylinder along X from x0 to x1, axis at height z_axis."""
    return Pos(x0, 0, z_axis) * Rot(0, 90, 0) * Cylinder(dia / 2, x1 - x0, align=BOTTOM)


def _hex_prism(af: float, h: float) -> Part:
    return extrude(RegularPolygon(af / 2, 6, major_radius=False), amount=h)


# ---------------------------------------------------------------- sockets
def socket(od: float, nominal: float, points: int, h: float, *, clr: float, plug: bool = True) -> Part:
    """Standing socket. With plug: drive end up, on a peg matching its nominal nut. Without: hex side up, on a flat floor.

    Pocket: the socket's height plus clr above it.
    Peg: across-flats = nominal (no clearance), height = nominal / 2.
    12-point peg is two hexes 30 deg apart.
    """
    pocket = Cylinder((od + clr) / 2, h + clr, align=BOTTOM)
    if not plug:
        return pocket
    peg_h = nominal / 2
    peg = _hex_prism(nominal, peg_h)
    if points == 12:
        peg = peg + Rot(0, 0, 30) * _hex_prism(nominal, peg_h)
    return pocket - peg


# ---------------------------------------------------------------- ratchet
def ratchet_axis_z(r: dict[str, float], *, clr: float) -> float:
    """Height of the shaft void's axis in the ratchet's local frame.

    The stud tip sits clr above z = 0 (the stud hole is deepened by clr).
    """
    return clr + r["stud_above_shaft"] + (r["shaft_dia"] + clr) / 2


def ratchet(
    r: dict[str, float], *, clr: float, wide_from: float, wide_extra: float
) -> Part:
    """Ratchet lying stud-down, head at +X.

    The stud hole is round (fits any stud rotation) and deepened by clr so
    the head rests on its shelf rather than on the stud tip. The shaft is a
    cylinder at its true height (underside 3.8 mm above the shelf). Head and
    neck top out level with the top of the shaft; the knob sits on top. The
    neck's underside slopes from the shaft down to the head's underside.

    From X = wide_from up to the neck the shaft void is wide_extra larger in
    diameter (same axis), and the neck starts at that larger size.
    """
    L = r["length"]
    R = (r["head_dia"] + clr) / 2
    w = r["shaft_dia"] + clr
    w_wide = w + wide_extra

    x_head = L / 2 - r["head_dia"] / 2          # head centre
    x_neck = L / 2 - r["neck_end"]              # shaft at full diameter from here
    shelf = r["stud_len"] + clr                 # head underside
    z_axis = ratchet_axis_z(r, clr=clr)
    shaft_top = z_axis + w / 2
    knob_top = clr + r["stack"] + clr           # stud tip is clr up; clr above knob

    stud = Pos(x_head, 0, 0) * Cylinder((r["stud_ac"] + clr) / 2, shelf, align=BOTTOM)

    head = Pos(x_head, 0, shelf) * Cylinder(R, shaft_top - shelf, align=BOTTOM)

    # Neck: loft from the shaft circle at x_neck to an ellipse spanning the
    # head's full height at the tangent point, so in plan it follows the
    # tangent lines from shaft to head circle.
    vx, vy = x_neck - x_head, w_wide / 2
    d = hypot(vx, vy)
    a = atan2(vy, vx) - acos(R / d)             # upper tangent point
    tx, ty = x_head + R * cos(a), R * sin(a)
    assert ty > 0
    hz = (shaft_top - shelf) / 2
    neck = loft([
        Pos(x_neck, 0, z_axis) * Rot(0, 90, 0) * Circle(w_wide / 2),
        Pos(tx, 0, shelf + hz) * Rot(0, 90, 0) * Ellipse(hz, ty),
    ])

    knob = Pos(x_head, 0, shaft_top) * Cylinder(
        (r["knob_dia"] + clr) / 2, knob_top - shaft_top, align=BOTTOM
    )

    assert -L / 2 < wide_from < x_neck
    shaft = _rod_x(w, -L / 2 - clr / 2, wide_from + 1.0, z_axis)
    wide = _rod_x(w_wide, wide_from, x_neck, z_axis)

    return stud + head + neck + knob + shaft + wide


# ---------------------------------------------------------------- extension
def extension(e: dict[str, float], *, clr: float) -> Part:
    """Extension lying flat, female end at +X, resting on the female end."""
    L = e["length"]
    z = (e["female_od"] + clr) / 2              # common axis
    x_f = L / 2 - e["female_len"]
    female = _rod_x(e["female_od"] + clr, x_f, L / 2 + clr / 2, z)
    shaft = _rod_x(e["shaft_dia"] + clr, -L / 2 - clr / 2, x_f + 0.5, z)
    return female + shaft


# ---------------------------------------------------------------- reducer
def reducer(rd: dict[str, float], *, clr: float) -> Part:
    """Reducer lying flat, body at +X, male stud toward -X, resting on body."""
    L = rd["length"]
    z = (rd["body_dia"] + clr) / 2
    x_b = L / 2 - rd["body_len"]
    body = _rod_x(rd["body_dia"] + clr, x_b, L / 2 + clr / 2, z)
    stud = _rod_x(rd["stud_ac"] + clr, -L / 2 - clr / 2, x_b + 0.5, z)
    return body + stud


# ---------------------------------------------------------------- disc
def disc(dk: dict[str, float], *, clr: float) -> Part:
    """Disc lying flat."""
    return Cylinder((dk["dia"] + clr) / 2, dk["thick"] + clr, align=BOTTOM)


# ---------------------------------------------------------------- labels
def label(txt: str, *, size: float, depth: float) -> Part:
    """Text inlay, centred in plan, z from -depth to 0 (top face at z = 0)."""
    t = Text(txt, size, font="Arial", font_style=FontStyle.BOLD,
             align=(Align.CENTER, Align.CENTER))
    return Pos(0, 0, -depth) * extrude(t, amount=depth)
