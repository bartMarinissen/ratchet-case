# Layout for 2 × 6 gridfinity cells

251.5 × 83.5 mm outside, with the same three hinges and latch as [the layout of 97.2 mm deep](HINGE_LAYOUT.md). Nothing is stacked. **This is a plan only:** `full_case.py` still builds the other layout.

![layout](grid_layout.png)

```
uv run --group plan grid_layout.py                          # rewrites grid_layout.png and .csv
uv run --group plan grid_layout.py --wall 1.4 --out try     # try something else
```

Here the size is given, and the script prints how much room is left. Every field of `GridPlan` is an option.

## Arrangement

- **Metric at the front, imperial at the back,** large to small from left to right. The large imperial sockets are smaller than the large metric ones, which leaves more room at the hinges.
- **Metric:** 15 to 9 mm along the ratchet's shaft, which also lifts them over the clasp. 8 to 4 mm in a block of 2 × 4 in the front right corner.
- **Ratchet** in the middle, with its handle at the left wall.
- **Imperial 6-points:** 9/16 and 17/32 behind the handle, 1/2 to 7/16 between the handle and the extender. The others along the back: 13/32 below the middle hinge, 3/8 to 7/32 between the middle and the right hinge, 3/16 and 5/32 below the right one.
- **12-points** in a row of their own, right of the ratchet's head.
- **Extender** at the back, between the left and the middle hinge.
- **Driver disk** on its edge at the front, behind the clasp. It is the tallest thing in the case, and does not go near the hinges: its pocket in the lid would run into those of the sockets in front of it.
- **Adapter** on its end, stud down, right of the disk.
- **Finger cutouts** on both sides of the shaft, up to the ratchet's head: behind it 71 mm long and 12.4 mm deep, 16.7 mm for the last 33 mm, and in front of it 36 mm long and 12.9 mm deep. The one in front ends at the disk.

## Labels

- 1/2, 15/32 and 7/16 have none: the extender needs that room. Their numbers could go on the pegs they stand on.
- Extender, adapter and disk have none either.

## What was squeezed

| | was | now |
|---|---|---|
| Walls between voids, and to hinges and clasp | 2.0 mm | 1.5 mm |
| Wall at the back, next to the bevels | 2.0 mm | 1.5 mm |
| Room around labels | 1.0 mm | 0.8 mm |
| Font size of the labels | 4.5 mm | 4.3 mm |
| Front labels to the outside | 2.0 mm | 1.7 mm |

The middle hinge is 2 mm right of the middle, to keep the thick end of the extender away from 7/16.

## Heights

| | below the parting plane | above it |
|---|---|---|
| Driver disk, on its edge | 25.2 | 10 |
| Ratchet, as before | 21.6 | 10.15 |
| Adapter, on its end | 20.2 | 6 |
| 15 mm socket; the others are shorter | 16.2 | 10 |

The disk decides the height of the bottom half: 27.2 mm with a floor of 2 mm, instead of 24. The lid stays 12 mm. With gridfinity feet under it, a bottom of 30 mm makes the whole case 42 mm, exactly 6 units: the disk then ends just above the feet.

## Checked in 3D

Once, with the checks of `full_case.py`, a bottom of 30 mm and no gridfinity feet. The lid opens to 104° with all tools in, all tools fit when it is closed, and hinges and latch go on and work as before. Walls in the bottom are at least 1.5 mm.

Pockets in the lid are wider at the front, so that the tools clear them while it turns. That makes some walls in the lid thin, at the parting plane only:

- **1/2 and the ratchet's shaft:** 0.7 mm left.
- **7/16 and the shaft, adapter and the ratchet's head:** 1.0 and 1.1 mm left.

It also decides two distances: the disk is 3.6 mm from the clasp instead of 1.5, because the latch goes 8.4 mm deep into the lid, and the block of small metric sockets is 0.7 mm further from the front than the others, because its last label is in the rounded corner.

The walls to the outside and to the hinges are 1.5 mm, below the 1.8 mm that `full_case.py` checks for. It also warns about 61 mm² of overhang in the lid: those are faces without thickness at the parting plane, not something that is there in the print.

`full_case.py` needs two changes for this layout: the adapter sticks out 6 mm, not 10 like the sockets, and the chamfers around the lid's pockets are 1.0 mm, not 1.5.

## Tried and dropped

| Variant | Result |
|---|---|
| Extender and adapter under the ratchet's handle | fits, but everything also fits without stacking |
| Imperial at the front, extender behind the ratchet's head, 8 to 4 mm in two rows past it | all labels stay, but little room for fingers at the shaft |
| The same, with the adapter behind 11 and 10 mm | all labels stay; a finger cutout of 38 mm long, behind the shaft only |
| Imperial at the front, 12-points left of the handle, 9 to 4 mm in one line at the back with the disk behind them | longer finger cutouts, but the disk is too close to the hinges |
