# Layout for 2 × 6 gridfinity cells

251.5 × 83.5 mm outside, with the same three hinges and latch as [the layout of 97.2 mm deep](HINGE_LAYOUT.md). Nothing is stacked. **This is a plan only:** `full_case.py` still builds the other layout.

![layout](grid_layout.png)

```
uv run --group plan grid_layout.py                          # rewrites grid_layout.png and .csv
uv run --group plan grid_layout.py --wall 1.4 --out try     # try something else
```

Here the size is given, and the script prints how much room is left. Every field of `GridPlan` is an option.

## Arrangement

- **Imperial at the front, metric at the back,** large to small from left to right.
- **Imperial row:** the first nine line up along the ratchet's shaft, which also lifts them over the clasp. The five smallest line up at the front, which leaves room for fingers in front of the shaft.
- **Middle:** 12-points, then the ratchet, with its head at the right wall.
- **Metric:** 15 and 14 mm behind the 12-points. 13 to 10 mm along the shaft, in front of the extender. 9 to 4 mm in one line at the back.
- **Extender** at the back, between the left and the middle hinge.
- **Driver disk** on its edge, all the way at the back, halfway between the middle and the right hinge.
- **Adapter** on its end, stud down, in the front right corner.
- **Finger cutouts** on both sides of the shaft: behind it 13.4 mm deep and 107 mm long, in front 9.5 mm deep and 60 mm long, both up to the ratchet's head.

## Labels

- 13, 12, 11 and 10 mm have none: the extender needs that room. Their numbers could go on the pegs they stand on.
- Extender, adapter and disk have none either.

## What was squeezed

| | was | now |
|---|---|---|
| Walls between voids, and to hinges and clasp | 2.0 mm | 1.5 mm |
| Wall at the back, next to the bevels | 2.0 mm | 1.5 mm |
| Room around labels | 1.0 mm | 0.8 mm |
| Font size of the labels | 4.5 mm | 4.3 mm |
| Front labels to the outside | 2.0 mm | 1.7 mm |

The middle hinge is 2.7 mm right of the middle, because the extender has to fit between it and the 14 mm socket.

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

- **Disk:** its pocket runs into those of the 6.5 and 6 mm sockets, because it is so close to the hinges.
- **10 to 13 mm and the ratchet's shaft:** 0.6 mm left.
- **Ratchet's head and what is in front of it:** 1.05 mm left.

`full_case.py` needs two changes for this layout: the adapter sticks out 6 mm, not 10 like the sockets, and the chamfers around the lid's pockets are 1.0 mm, not 1.5.

## Tried and dropped

| Variant | Result |
|---|---|
| Extender and adapter under the ratchet's handle | fits, but everything also fits without stacking |
| Extender behind the ratchet's head, 8 to 4 mm in two rows past it | all labels stay, but little room for fingers at the shaft |
| The same, with the adapter behind 11 and 10 mm | all labels stay; a finger cutout of 38 mm long, behind the shaft only |
