# Layout for 2 × 6 gridfinity cells

251.5 × 83.5 mm outside, with the same three hinges and latch as [the layout of 97.2 mm deep](HINGE_LAYOUT.md). Nothing is stacked. **This is a plan only:** `full_case.py` still builds the other layout.

![layout](grid_layout.png)

```
uv run --group plan grid_layout.py                          # rewrites grid_layout.png and .csv
uv run --group plan grid_layout.py --wall 1.4 --out try     # try something else
```

Here the size is given, and the script prints how much room is left. Every field of `GridPlan` is an option.

## Arrangement

- **Metric at the front, imperial at the back.** All sockets have a label.
- **Metric:** 15 to 9 mm along the ratchet's shaft, which also lifts them over the clasp. 8 to 4 mm in a block of 2 × 4 in the front right corner.
- **Ratchet** in the middle, with its handle at the left wall.
- **Extender** at the back between the left and the middle hinge, and the **adapter** next to it, on its end, stud down.
- **Imperial 6-points, left:** 3/8 to 5/32 in one line along the handle, in front of the extender. There is 0.15 mm to spare there, so none of the larger ones fit below its thick end.
- **Imperial 6-points, right:** 9/16 below the middle hinge, 17/32 to 7/16 between the middle and the right hinge, 13/32 below the right hinge.
- **12-points** in a row of their own, behind the small metric sockets.
- **Driver disk** on its edge at the front, between the clasp and the metric block. It is the tallest thing in the case, so it stays away from the hinges.
- **Finger cutouts** on both sides of the shaft, up to the ratchet's head: behind it 31 mm long and 13 mm deep, in front of it 36 mm long and 19 mm deep.

Extender, adapter and disk have no label.

## What was squeezed

| | was | now |
|---|---|---|
| Walls between voids, and to hinges and clasp | 2.0 mm | 1.5 mm |
| Wall at the back, next to the bevels | 2.0 mm | 1.5 mm |
| Room around labels | 1.0 mm | 0.7 mm |
| Font size of the labels | 4.5 mm | 4.3 mm |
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

Pockets in the lid are wider at the front, so that the tools clear them while it turns. Walls between them are still 1.46 mm or more. For that, 2.0 mm of extra room in front of the disk was needed, and 1.3 mm between 9/16 and the row of small imperial sockets. The block of small metric sockets is 0.7 mm further from the front than the others, because its last label is in the rounded corner.

The walls to the outside and to the hinges are 1.5 mm, below the 1.8 mm that `full_case.py` checks for. It also warns about 173 mm² of overhang in the lid: those are faces without thickness, at the parting plane and in the relief above a label, not something that is there in the print.

`full_case.py` needs two changes for this layout: the adapter sticks out 6 mm, not 10 like the sockets, and the chamfers around the lid's pockets are 1.0 mm, not 1.5.

## Tried and dropped

| Variant | Result |
|---|---|
| Extender and adapter under the ratchet's handle | fits, but everything also fits without stacking |
| Imperial at the front, extender behind the ratchet's head, 8 to 4 mm in two rows past it | all labels stay, but little room for fingers at the shaft |
| The same, with the adapter behind 11 and 10 mm | all labels stay; a finger cutout of 38 mm long, behind the shaft only |
| Imperial at the front, 12-points left of the handle, 9 to 4 mm in one line at the back with the disk behind them | longer finger cutouts, but the disk is too close to the hinges |
| Metric at the front, extender between the left and the middle hinge, and the large imperial sockets in front of it | no room for the labels of 1/2, 15/32 and 7/16 |
| Extender right behind the ratchet's handle, and small imperial sockets behind it | everything fits, but the extender belongs between the hinges |
