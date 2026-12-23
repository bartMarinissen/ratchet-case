# Layout for the case with hinges and a clasp

Agreed layout, **not built yet**: the box waits for the hinge to be finished. `layout.py` and its exported files still hold the earlier layout for a plain rectangular case.

![layout](hinge_layout.png)

246.8 × 93.2 mm outside, with 2 mm outer walls and hinges and clasp 4 mm deep. **The size is a result, not a limit:** `hinge_layout.py` stacks the rows from the front to the back, so with a bigger hinge the box gets bigger.

It is a plan view only, with the spacing rules of `layout.py`: 2 mm between voids, and to hinges and clasp (`WALL`); 1 mm around labels (`LABEL_GAP`). The full 3D gap check still has to be run when it is built.

## Changing it

```
uv run --group plan hinge_layout.py
```

This rewrites `hinge_layout.png` and `hinge_layout.csv` (all positions, in mm from the front left outside corner), and prints the size, what sets the depth, and anything too close. To try something without touching those two files, give it another name:

```
uv run --group plan hinge_layout.py --hinge-depth 8.8 --out try
```

Every field of `Plan` in the script is an option (`--help` lists them). Once the real hinge is known, change the defaults there. Tool sizes come from `inventory.py`.

## Arrangement

Seen from above, hinges at the back (top of the picture), clasp at the front.

- **Labels** go below their item, or beside it: right of the extender and the adapter, and right of the driver disk, rotated 90°. A label beside a part slips forward if a hinge is in the way.
- **Fat ends** face away from the ratchet head, except in the 12-points and the adapter.
- **Top row:** the 12-points on one level line with equal gaps, against the left hinge; then the extender; then the adapter.
  - The space left of the extender's thick end is kept clear (16.4 mm).
  - The thick end is over the low, large metric sockets; the shaft passes in front of the middle hinge. The adapter, 1 mm thinner, is over the high, small ones.
- **Metric row:** 15 to 10 mm are aligned at the bottom, 2 mm higher than they could be. 9 to 4 mm are aligned at the top. 9 mm is tucked against 10 mm, which shortens the case. This row sets the length.
- **Middle:** ratchet, then driver disk. The gaps left of the ratchet, between the two, and right of the disk's label are equal.
- **Finger cutout:** for the ratchet only, directly behind the neck. The extender does not need one.
- **Imperial row:** sockets whose label the clasp would touch are raised (13/32, 3/8 and 11/32). The ones left of them rise to that height in a straight line, starting from 0 at 9/16. The rest are aligned at the bottom.

## Hinge depth

Measured from the back of the case. The middle hinge has the extender's shaft in front of it, so it is the one that counts: up to 4.4 mm costs nothing, and every mm beyond that makes the box 1 mm deeper.

There is a second top row, `--top-row between`, with the adapter and 12-points between the left two hinges and the extender between the right two. Nothing but labels is in front of a hinge then, so its depth does not depend on the hinge. **From a hinge of about 5.4 mm it gives the smaller box.**

| Hinge depth | `front` (agreed) | `between` |
|---|---|---|
| 4 | 93.2 | 94.2 |
| 6 | 94.8 | 94.2 |
| 8.8, what `hinge_flats.py` needs now | 97.6 | 94.2 |
| 12 | 100.8 | 94.2 |

## Clasp

Centred, 40 mm wide; its depth of 4 mm is an assumption. It can be up to **96 mm** wide without changing the box: 15/32, 7/16 and 5/16 are then raised as well. From 97 mm on 9/32 has to be raised too, which pushes the ratchet back, and the box grows (at 110 mm: 247.7 × 95.8). A deeper clasp fits too: 40 mm wide up to 7 mm deep, 96 mm wide at least 6 mm deep.

## Tried and dropped

To save going round again. Clear space is what is left beside the extender's thick end.

| Variant | Result |
|---|---|
| Side hinges 15 mm from the ends | same box; clear space 9.4 instead of 16.4 |
| Side hinges 5 mm from the ends | 0.5 deeper: the 5/16 label lands on the 14 mm socket |
| 12-points with uneven gaps and heights, 1/4 in front of the left hinge at 15 mm | clear space 23, but they have to be on a line with equal gaps |
| The same on a line with equal gaps | clear space 7 to 10 |
| Extender left, 12-points and adapter right | 1.7 deeper than `between`: the 12-points' labels are over the high, small metric sockets |
| Whole metric row aligned at the top | about 2.3 deeper |
| Metric 15 to 10 mm as low as possible (`--metric-raise 0`) | 0.6 shorter, but their labels are 1 mm from the shaft |
| Imperial row interrupted by the clasp | does not fit: about 16 mm spare for a 40 mm clasp |
| Labels beside the sockets at the clasp | does not fit, unless rotated 90° |

## Open

- The hinge: its shape and depth, and with that which top row is best.
- The clasp: its design, width and depth.
- A finger recess beside the extender's thick end: the space is there, nothing is cut yet.
