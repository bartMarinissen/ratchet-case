# Layout for 2 × 6 gridfinity cells

251.5 × 83.5 mm outside, with the same three hinges and latch as [the layout of 97.2 mm deep](HINGE_LAYOUT.md). Nothing is stacked, and all sockets keep their label. **This is a plan only:** `full_case.py` still builds the other layout.

![layout](grid_layout.png)

```
uv run --group plan grid_layout.py                          # rewrites grid_layout.png and .csv
uv run --group plan grid_layout.py --wall 1.4 --out try     # try something else
```

Here the size is given, and the script prints how much room is left. Every field of `GridPlan` is an option.

## Arrangement

- **Imperial at the front, metric at the back,** large to small from left to right.
- **Imperial row:** the large ones line up along the ratchet's shaft, which also lifts them over the clasp. The six small ones line up at the front, under the ratchet's head.
- **Metric:** 15 to 9 mm along the shaft, with their labels in one line. 8 to 4 mm in two rows of four past the head. Those columns continue in the small imperial sockets at the front.
- **12-points** past the head, between the small imperial and the small metric sockets.
- **Driver disk** on its edge at the back, halfway between two hinges.
- **Extender** at the back: thin end behind the 9 mm socket, thick end behind the ratchet's head.
- **Adapter** on its end, stud down, beside the 9 mm socket.
- **No labels** on extender, adapter and disk.
- **Finger cutout** around the ratchet's neck: behind it, and a small one in front.

## What was squeezed

| | was | now |
|---|---|---|
| Walls between voids, and to hinges and clasp | 2.0 mm | 1.5 mm |
| Room around labels | 1.0 mm | 0.8 mm |
| Font size of the labels | 4.5 mm | 4.3 mm |
| Front labels to the outside | 2.0 mm | 1.7 mm |

The tightest line runs from front to back through the small imperial sockets, the ratchet, the 9 mm socket, the extender and the middle hinge. It has 0.66 mm to spare, all of it put in front of the ratchet.

## Heights

| | below the parting plane | above it |
|---|---|---|
| Driver disk, on its edge | 25.2 | 10 |
| Ratchet, as before | 21.6 | 10.15 |
| Adapter, on its end | 20.2 | 6 |
| 15 mm socket; the others are shorter | 16.2 | 10 |

The disk decides the height of the bottom half: 27.2 mm with a floor of 2 mm, instead of 24. The lid stays 12 mm. With gridfinity feet under it, a bottom of 30 mm makes the whole case 42 mm, exactly 6 units: the disk then ends just above the feet.

## Checked in 3D

Once, with the checks of `full_case.py`, a bottom of 30 mm and no gridfinity feet:

- The lid opens to 104° with all tools in, and all tools fit when it is closed.
- Hinges and latch go on and work as before.
- Walls are at least 1.5 mm in the bottom, and 1.3 mm between pockets in the lid.

Two things have to change in `full_case.py` for that:

- The adapter sticks out 6 mm, not 10 like the sockets. Otherwise only 0.4 mm of lid is left between its pocket and the ratchet's.
- The chamfers around the lid's pockets are 1.0 mm, not 1.5: the back row is 1.5 mm from the hinges.
