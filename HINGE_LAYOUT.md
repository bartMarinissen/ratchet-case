# Layout for the case with hinges and a clasp

The layout of the case. `full_case.py` builds the case from it ([README](README.md#the-whole-case)); `layout.py` and its exported files still hold the earlier layout for a plain rectangular case.

![layout](hinge_layout.png)

249.1 × 97.2 mm outside, with the flush hinge and the 50 mm latch. **The size is a result, not a limit:** `hinge_layout.py` stacks the rows from the front to the back, so with a bigger hinge the box gets bigger.

At the back, voids stay 6 mm from the outside (`back_edge`): the bevels that let the lid open take 4 mm off there, all along the case, and 2 mm of wall has to be left. Behind the 12-points it is 6.3 mm (`twelve_edge`), for the chamfer of their pockets in the lid, 1.5 mm, and the lid's rim, 0.8 mm. At the sides it is 3.1 mm (`side_edge`): the ledge that `full_case.py` cuts along the edge, 1.1 mm, and again 2 mm of wall. At the front, where only labels come close, it is 2 mm (`edge`).

It is a plan view only, with the spacing rules of `layout.py`: 2 mm between voids, and to hinges and clasp (`WALL`); 1 mm around labels (`LABEL_GAP`). `full_case.py` checks the gaps in 3D.

## Changing it

```
uv run --group plan hinge_layout.py
```

This rewrites `hinge_layout.png` and `hinge_layout.csv` (all positions, in mm from the front left outside corner), and prints the size, what sets the depth, and anything too close. To try something without touching those two files, give it another name:

```
uv run --group plan hinge_layout.py --hinge-depth 10 --out try
```

Every field of `Plan` in the script is an option (`--help` lists them). The defaults are the sizes of the real hinge and latch. Tool sizes come from `inventory.py`.

## Arrangement

Seen from above, hinges at the back (top of the picture), clasp at the front.

- **Labels** go below their item, or beside it: right of the extender and the adapter, and right of the driver disk, rotated 90°. A label beside a part slips forward if a hinge is in the way.
- **Fat ends** face away from the ratchet head, except in the 12-points and the adapter.
- **Top row:** the 12-points on one line with equal gaps, against the left hinge; then the extender; then the adapter.
  - The line of the 12-points drops 3° to the right (`twelve_tilt`). That puts the 3/8 socket 0.9 mm further forward, and saves 0.2 mm of depth. Level, the 12-points would set the depth; now the adapter does. From 6° on the 1/4 socket would.
  - The space left of the extender's thick end is kept clear (16.8 mm).
  - The thick end is over the low, large metric sockets; the shaft passes in front of the middle hinge. The adapter, 1 mm thinner, is over the high, small ones.
- **Metric row:** 15 to 10 mm are aligned at the bottom, 2 mm higher than they could be. 9 to 4 mm are aligned at the top. 9 mm is tucked against 10 mm, which shortens the case. This row sets the length.
- **Middle:** ratchet, then driver disk. The gaps left of the ratchet, between the two, and right of the disk's label are equal.
- **Finger cutout:** for the ratchet only, directly behind the neck. The extender does not need one.
- **Imperial row:** sockets that the clasp or its walls would touch are raised. The ones left of them rise to that height in a straight line, starting from 0 at 9/16. The rest are aligned at the bottom.

## Hinge depth

8.25 mm, measured from the back of the case, for the room the ears need in the lid. The middle hinge has the extender's shaft in front of it.

There is a second top row, `--top-row between`, with the adapter and 12-points between the left two hinges and the extender between the right two. Nothing but labels is in front of a hinge then, so its depth does not depend on the hinge. With this hinge, `front` still gives the smaller box, because the adapter and the 12-points need the same depth as the hinge:

| Top row | Outside |
|---|---|
| `front` (built) | 249.1 × 97.2 |
| `between` | 249.1 × 98.2 |

## Clasp

Centred. The recess is 50 mm wide and 7 mm deep where it meets the labels. `clasp_width` is 58, so there is 4 mm of solid wall on each side of it, for the cones and teeth; that costs nothing. In the lid the recess is 8.4 mm deep, which stays well clear of the raised sockets.

## Tried and dropped

Compared with hinges and clasp of 4 mm deep, so the sizes are of that time.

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

- A finger recess beside the extender's thick end: the space is there, nothing is cut yet.
