# Layout for the case with hinges and a clasp

Agreed layout, **not built yet**: the box waits for the hinge to be finished. `layout.py` and the exported files still hold the earlier layout for a plain rectangular case.

![layout](hinge_layout.png)

Outside size 246.8 × 93.2 mm, with 2 mm outer walls. Checked in plan view only, with the rules of `layout.py`: 2 mm between voids (`WALL`), 1 mm around labels (`LABEL_GAP`), `CLR` included in every void. The 2 mm to hinges and clasp is the same rule. The full 3D gap check still has to be run when it is built.

## Arrangement

Seen from above, hinges at the back (top of the picture), clasp at the front.

- **Labels** go below their item, or beside it. The ones beside are the extender's and adapter's (right) and the driver disk's (right, rotated 90°).
- **Fat ends** face away from the ratchet head, in every row except the 12-points and the adapter.
- **Top row:** the 12-points on one level line, 2 mm apart, against the left hinge; then the extender; then the adapter.
  - The space left of the extender's thick end is kept clear (16.4 mm).
  - The extender's thick end is over the low, large metric sockets; its shaft passes in front of the middle hinge. The adapter, 1 mm thinner, is over the high, small ones. This saves 1 mm of depth.
- **Metric row:** 15 to 10 mm are aligned at the bottom, with their labels 3 mm from the ratchet shaft. 9 to 4 mm are aligned at the top. 9 mm is tucked against 10 mm, which shortens the case.
- **Middle:** ratchet, then driver disk. The gaps left of the ratchet, between the two, and right of the disk's label are equal (3.6 mm).
- **Finger cutout:** for the ratchet only, directly behind the neck. The extender does not need one.
- **Imperial row:** 13/32, 3/8 and 11/32 are raised 2.9 mm so that their labels clear the clasp. The sockets left of them rise to that height in a straight line, starting from 0 at 9/16. The rest are aligned at the bottom.

## Hinges and clasp

| | Width | Depth | Position |
|---|---|---|---|
| 3 hinges | 16 | 4 | one centred, the others 8 mm from the ends |
| clasp | 40, can grow to 96 | 4 (assumed) | centred |

- **Middle hinge:** at most 4.4 mm deep, because the extender's shaft is in front of it. Beyond 4 mm the extender has to move forward by the difference.
- **Right hinge:** at most 7.1 mm deep, because of the adapter's label; that label can move.
- The hinge in `hinge_flats.py` needs about 8.8 mm from the back of the case, so as it is it does not fit in the middle.

### How wide the clasp can be

Centred and 4 mm deep, up to **96 mm** without changing the size of the box. The same rule applies: raise every socket whose label the clasp would touch.

| Clasp width | Raised sockets |
|---|---|
| 40 | 13/32, 3/8, 11/32 |
| 46 to 64 | also 7/16 |
| 70 to 76 | also 5/16 |
| 82 to 96 | also 15/32 |
| 97 and up | also 9/32, which pushes the ratchet back: box about 2.6 mm deeper |

Only the widths listed were tried; the changes happen somewhere between them. A deeper clasp is possible too: 40 mm wide up to 7 mm deep, 94 mm wide at least 6 mm deep.

## Positions

In mm, from the front left outside corner of the case: X to the right, Y to the back. Labels by the centre of their text box.

### Sockets

| Row | Socket | X | Y | Label X | Label Y |
|---|---|---|---|---|---|
| imperial | 9/16" | 12.20 | 16.65 | 12.20 | 3.76 |
| imperial | 17/32" | 34.52 | 16.20 | 34.52 | 4.41 |
| imperial | 1/2" | 55.37 | 16.41 | 55.37 | 5.04 |
| imperial | 15/32" | 75.21 | 16.39 | 75.21 | 5.60 |
| imperial | 7/16" | 94.46 | 16.95 | 94.46 | 6.16 |
| imperial | 13/32" | 112.74 | 16.53 | 112.74 | 6.69 |
| imperial | 3/8" | 130.09 | 16.53 | 130.09 | 6.69 |
| imperial | 11/32" | 147.03 | 16.13 | 147.03 | 6.69 |
| imperial | 5/16" | 162.87 | 12.50 | 162.87 | 3.76 |
| imperial | 9/32" | 178.07 | 12.55 | 178.07 | 3.76 |
| imperial | 1/4" | 193.27 | 12.50 | 193.27 | 3.78 |
| imperial | 7/32" | 208.42 | 12.50 | 208.42 | 3.76 |
| imperial | 3/16" | 223.57 | 12.50 | 223.57 | 3.76 |
| imperial | 5/32" | 238.72 | 12.50 | 238.72 | 3.76 |
| metric | 15mm | 13.15 | 62.01 | 13.15 | 48.21 |
| metric | 14mm | 36.48 | 61.06 | 36.48 | 48.27 |
| metric | 13mm | 57.27 | 59.51 | 57.27 | 48.18 |
| metric | 12mm | 76.17 | 59.11 | 76.17 | 48.23 |
| metric | 11mm | 94.52 | 58.96 | 94.52 | 48.27 |
| metric | 10mm | 111.74 | 58.01 | 111.74 | 48.18 |
| metric | 9mm | 125.53 | 65.92 | 125.53 | 56.49 |
| metric | 8mm | 140.37 | 66.57 | 140.37 | 57.79 |
| metric | 7mm | 154.57 | 66.57 | 154.57 | 57.88 |
| metric | 6.5mm | 168.72 | 66.62 | 168.72 | 57.89 |
| metric | 6mm | 182.77 | 66.67 | 182.77 | 57.99 |
| metric | 5.5mm | 196.77 | 66.67 | 196.77 | 58.03 |
| metric | 5mm | 210.77 | 66.67 | 210.77 | 58.03 |
| metric | 4.5mm | 224.77 | 66.67 | 224.77 | 58.03 |
| metric | 4mm | 238.77 | 66.67 | 238.77 | 58.08 |
| 12-point | 1/4" | 32.05 | 82.92 | 32.05 | 74.20 |
| 12-point | 5/16" | 47.25 | 82.92 | 47.25 | 73.08 |
| 12-point | 3/8" | 64.55 | 82.92 | 64.55 | 72.08 |

### Other parts

| Part | X from | X to | Y of axis or centre | Label X | Label Y |
|---|---|---|---|---|---|
| ratchet, head to the right | 5.56 | 198.06 | 36.90 | | |
| driver disk | 201.62 | 236.82 | 37.78 | 239.52 | 37.78 |
| extender, thick end left | 89.13 | 160.13 | 81.12 | 170.33 | 81.12 |
| adapter, stud left | 194.57 | 220.77 | 82.92 | 229.79 | 82.92 |

Finger cutout: X 123.1 to 158.1, Y 25.7 to 53.8.

## Open

- The hinge: its final shape, and whether it fits in 4 mm.
- The clasp: its design, width and depth.
- A finger recess beside the extender's thick end: the space is there, nothing is cut yet.
