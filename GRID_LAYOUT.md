# Layout for 2 × 6 gridfinity cells

251.5 × 83.5 mm outside, with the same three hinges and latch as [the layout of 97.2 mm deep](HINGE_LAYOUT.md). Nothing is stacked. **This is a plan only:** `full_case.py` still builds the other layout.

![layout](grid_layout.png)

```
uv run --group plan grid_layout.py                          # rewrites grid_layout.png and .csv
uv run --group plan grid_layout.py --wall 1.4 --out try     # try something else
```

Here the size is given, and the script prints how much room is left. Every field of `GridPlan` is an option.

## Arrangement

- **Metric at the front, imperial at the back.** Everything but the ratchet has a label.
- **Metric:** 15 to 9 mm along the ratchet's shaft, which also lifts them over the clasp. 8 to 4 mm in a block of 2 × 4 in the front right corner.
- **Ratchet** in the middle, with its handle at the left wall.
- **Imperial 6-points** increase to the right, in columns of two with the larger one in front, along the shaft: 5/32 and 3/16, 7/32 and 1/4, 9/32 and 5/16, 11/32 and 3/8, 13/32 and 7/16. The columns have equal gaps between the two, so they taper to the left. Then 15/32 to 9/16 in one row with their front edges in line, as far back as the middle hinge lets them. The labels are upright, right of the sockets: with labels below them, two rows would be too deep.
- **Extender** at the back right of those, behind the ratchet's head, with its thick end in front of the right hinge.
- **12-points** in a row of their own, behind the small metric sockets.
- **Adapter** on its end, stud down, in front of the ratchet's head.
- **Driver disk** on its edge behind the ratchet's shaft, in front of 15/32 and 1/2 and right next to the label of 7/16. It is the tallest thing in the case, so it does not go near the hinges.
- **Finger cutout** across the ratchet's shaft and neck, right of 9 mm and the disk: 29.8 mm wide, 11.1 mm behind the shaft and 18.4 mm in front of it. It stays 2.1 mm further than needed in the bottom from the clasp, because the latch goes deeper into the lid, and from the sockets behind it, because their pockets are wider in the lid.

The labels of disk and extender are 1.5 mm behind them. The adapter's is left of it, 3 mm in front of its middle.

## What was squeezed

| | was | now |
|---|---|---|
| Walls between voids, and to hinges and clasp | 2.0 mm | 1.5 mm |
| Wall at the back, next to the bevels | 2.0 mm | 1.5 mm |
| Room around labels | 1.0 mm | 0.5 mm |
| Font size of the labels | 4.5 mm | 4.0 mm |
| Front labels to the outside | 2.0 mm | 1.7 mm |

The middle hinge is exactly in the middle.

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

Pockets in the lid are wider at the front, so that the tools clear them while it turns. The thinnest walls between them are 0.75 mm between the adapter and the ratchet's head, and 0.8 mm between the shaft and the sockets behind it and between 7/16 and 13/32. The block of small metric sockets is 0.7 mm further from the front than the others, because its last label is in the rounded corner.

The walls to the outside and to the hinges are 1.5 mm, below the 1.8 mm that `full_case.py` checks for. It also warns about 59 mm² of overhang in the lid: those are faces without thickness, at the parting plane and in the relief above a label, not something that is there in the print.

`full_case.py` needs three changes for this layout: the extender lies the other way round, the adapter sticks out 6 mm, not 10 like the sockets, and the chamfers around the lid's pockets are 1.0 mm, not 1.5.

## Tried and dropped

| Variant | Result |
|---|---|
| The four largest imperial sockets on a slanted line, from large to small (commit 3324665) or from small to large | fits, but less calm than a straight front edge |
| Disk at the front, behind the clasp (commit 047c5a6) | fits, but takes the room in front of the ratchet's neck. It has to be 2.1 mm further from the clasp than other things, because the latch goes deeper into the lid |
| The four largest from small to large, thick end of the extender to the left (commit a815d36) | fits, with all sizes in one order, but 2 mm less room near the ratchet's head |
| 12-points from small to large | fits, but 3/8 is then close to the extender's thick end |
| The line of the four largest starting at the shaft, next to 7/16 (commit 5d81c20) | fits, but takes the room behind the shaft |
| 1/2 in front, between 15/32 and 17/32 at the back (commit c442e83) | fits with more room, but the four largest are not in line |
| Columns with the smaller one in front, and 15/32 to 9/16 in one line at the back (commit 9cde101) | fits, but the line at the back is full: 0.3 mm to spare |
| Imperial in two rows, 5/32 to 5/16 in front of 11/32 to 9/16 (commit c6b9ccd) | larger labels and more room between things, but the sizes increase per row, not from left to right |
| 9/16 in the left corner, a block of small imperial sockets and a stack of four right of it | fits, but the sizes are not in one order |
| All labels upright | too wide for the metric sockets and the 12-points |
| 3/8 to 5/32 in a block of 2 × 4, 17/32 to 13/32 at the back | more room behind the shaft, but the block is not all small sizes |
| 9/16 to 7/16 together at the back, 13/32 in the left corner | 13/32 is out of order, and the row at the back is full |
| Six small imperial sockets in one line along the handle, 13/32 to 11/32 behind them, and the extender on the right | 7/16 only fits on the other side of the extender |
| Extender between the left and the middle hinge, small imperial sockets in front of it | everything fits and has a label, but less room for fingers behind the shaft |
| Extender and adapter under the ratchet's handle | fits, but everything also fits without stacking |
| Imperial at the front, extender behind the ratchet's head, 8 to 4 mm in two rows past it | all labels stay, but little room for fingers at the shaft |
| The same, with the adapter behind 11 and 10 mm | all labels stay; a finger cutout of 38 mm long, behind the shaft only |
| Imperial at the front, 12-points left of the handle, 9 to 4 mm in one line at the back with the disk behind them | longer finger cutouts, but the disk is too close to the hinges |
| Metric at the front, extender between the left and the middle hinge, and the large imperial sockets in front of it | no room for the labels of 1/2, 15/32 and 7/16 |
| Extender right behind the ratchet's handle, and small imperial sockets behind it | everything fits, but the extender belongs between the hinges |
