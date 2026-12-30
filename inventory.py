"""Measured inventory. All dimensions in mm. Edit measurements here only."""
from fractions import Fraction

INCH = 25.4

# (label, nominal across-flats mm, height, OD)
Socket = tuple[str, float, float, float]


def inch(frac: str) -> float:
    return float(Fraction(frac)) * INCH


# Sockets
# Measured heights vary, all around 21 mm. So all but the 15 mm one, which is much taller, get the same height.
SOCKET_HEIGHT = 21.0

# Each list is ordered handle-end first (i.e. from -X toward the ratchet head at +X).
METRIC_6PT: list[Socket] = [
    ("15mm", 15.0, 25.7, 21.8),
    ("14mm", 14.0, SOCKET_HEIGHT, 19.9),
    ("13mm", 13.0, SOCKET_HEIGHT, 16.8),
    ("12mm", 12.0, SOCKET_HEIGHT, 16.0),
    ("11mm", 11.0, SOCKET_HEIGHT, 15.7),
    ("10mm", 10.0, SOCKET_HEIGHT, 13.8),
    ("9mm", 9.0, SOCKET_HEIGHT, 13.0),
    ("8mm", 8.0, SOCKET_HEIGHT, 11.7),
    ("7mm", 7.0, SOCKET_HEIGHT, 11.7),
    ("6.5mm", 6.5, SOCKET_HEIGHT, 11.6),
    ("6mm", 6.0, SOCKET_HEIGHT, 11.5),
    ("5.5mm", 5.5, SOCKET_HEIGHT, 11.5),
    ("5mm", 5.0, SOCKET_HEIGHT, 11.5),
    ("4.5mm", 4.5, SOCKET_HEIGHT, 11.5),
    ("4mm", 4.0, SOCKET_HEIGHT, 11.5),
]

# Smallest at the handle end.
IMPERIAL_6PT: list[Socket] = [
    (f, inch(f), SOCKET_HEIGHT, od)
    for f, od in [
        ("5/32", 11.6), ("3/16", 11.6), ("7/32", 11.6), ("1/4", 11.6),
        ("9/32", 11.7), ("5/16", 11.6), ("11/32", 13.0), ("3/8", 13.8),
        ("13/32", 13.8), ("7/16", 15.7), ("15/32", 15.7), ("1/2", 16.9),
        ("17/32", 17.7), ("9/16", 19.9),
    ]
]

# Ordered as in the layout photo: smallest at the handle end.
IMPERIAL_12PT: list[Socket] = [
    (f, inch(f), SOCKET_HEIGHT, od)
    for f, od in [("1/4", 11.6), ("5/16", 13.8), ("3/8", 15.8)]
]

# Ratchet, lying stud-down. Knob sits inside the head footprint.
RATCHET: dict[str, float] = dict(
    length=192.0,
    head_dia=32.5,
    head_thick=15.8,        # max, includes the stud-side washer ring
    knob_h=4.0,
    stack=31.0,             # stud tip to knob top
    stud_above_shaft=15.0,  # stud tip to shaft underside
    stud_af=8.7,            # 3/8" drive, measured across flats
    stud_ac=12.45,          # across (rounded) corners
    shaft_dia=12.2,         # knurled grip is 12.0, so this covers both
    neck_end=40.0,          # shaft reaches full diameter this far from head end
)
RATCHET["stud_len"] = RATCHET["stack"] - RATCHET["head_thick"] - RATCHET["knob_h"]  # 11.2
RATCHET["knob_dia"] = RATCHET["head_dia"]  # not measured; the head is an upper bound

# Long extension, 3/8" drive. Female end + taper treated as full OD.
EXTENSION: dict[str, float] = dict(length=70.5, female_od=17.0, female_len=24.0, shaft_dia=11.6)

# 3/8" -> 1/4" reducer.
REDUCER: dict[str, float] = dict(
    body_dia=16.0, body_len=18.0, stud_af=6.3, stud_len=7.7)
REDUCER["length"] = REDUCER["body_len"] + REDUCER["stud_len"]  # 25.7
REDUCER["stud_ac"] = REDUCER["stud_af"] * 2 ** 0.5

# Blue disc, stored lying flat.
DISC: dict[str, float] = dict(dia=34.7, thick=4.0)
