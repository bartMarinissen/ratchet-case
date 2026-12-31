# Layout for 2 × 6 gridfinity cells

251.5 × 83.5 mm outside, with the same three hinges as [the layout of 97.2 mm deep](HINGE_LAYOUT.md), and a longer latch. Nothing is stacked. `grid_case.py` [builds the case](#the-case-in-3d) from it.

![layout](grid_layout.png)

```
uv run --group plan grid_layout.py                          # rewrites grid_layout.png and .csv
uv run --group plan grid_layout.py --wall 1.4 --out try     # try something else
```

Here the size is given, and the script prints how much room is left. Every field of `GridPlan` is an option.

## Design intent

What this case has to be. The rest of this page describes how the current version does it, and may change.

**A neat, logical order matters more than the tightest packing.** Most of the rules for the layout follow from this.

Size:

- It fits a footprint of 2 × 6 gridfinity cells. The height is free.
- Avoid stacking; try very hard not to need it.

Layout:

- Metric and imperial are separated, and like sizes sit together. Which goes where is open.
- Sizes follow a logical progression by position: within a subseries, and ideally within the entire series.
- Subseries form straight lines or rectangles. Lines may slant.
- Labels have the same orientation within a series. They are laser engraved, but count in the layout and its checks like everything else.
- It is clear which pocket a label belongs to, they have their units, and the 12-points are marked. Reading them well matters more than size.
- Labels still look right when the engraving is a few tenths of a millimetre off.
- The top of the lid shows what is inside, with labels.
- Everything weakly tries to be visually aligned, and centred in the space it has.
- The driver disk stands upright to save space.
- There is clear space beyond the thick end of the extender, to grab it. At the edge of the case that is a given: half of it sticks out above the bottom, and next to it there is only open air. The extender fits well near the hinges.
- The ratchet has a finger cutout. Its rims are rounded for comfort, not for space.

Case:

- The lid keeps a good margin of material above everything. The disk may have less.
- Nothing may interfere with the hinges or their cutouts at any point while the lid closes: no tools, pockets, walls or rims.
- The halves only touch at pads beside the latch, along the rear bevel and at the hinges, with air between them everywhere else. With few contact points, exactly where the latch applies its force, margins cause fewer problems. It also keeps anything from getting leverage on the hinges. The contact at the back is there for looks: a gap would show. What it could cost the hinges is left to the flex of the parts.
- A shadow line hides that air: a lip on the lid almost lands on a ledge around the bottom. The lip widens at 45° for strength.
- The ledge of 1.2 mm and the lip of 0.8 mm are the smallest comfortable sizes.

Chosen margins, which can change: 1.6 mm between the voids and the ledge, 2.5 mm of air between the halves.

## Arrangement

- **Metric at the front, imperial at the back.** Everything but the ratchet has a label.
- **Metric:** 15 to 9 mm along the ratchet's shaft, which also lifts them over the clasp. 8 to 4 mm in a block of 2 × 4 in the front right corner.
- **Ratchet** in the middle, with its handle at the left wall.
- **Imperial 6-points** increase to the right, in columns of two with the larger one in front, along the shaft: 5/32 and 3/16, 7/32 and 1/4, 9/32 and 5/16, 11/32 and 3/8, 13/32 and 7/16. The columns have equal gaps between the two, so they taper to the left. Then 15/32 to 9/16 with their centres on one slanted line. It starts in the middle between 13/32 and 7/16 and rises to the right, as far as the middle hinge lets 17/32 with a whole chamfer in the lid. The labels are upright, right of the sockets: with labels below them, two rows would be too deep.
- **Extender** at the back right of those, behind the ratchet's head, with its thick end in front of the right hinge.
- **12-points** in a row of their own, behind the small metric sockets.
- **Adapter** on its end, stud down, in front of the ratchet's neck, with its label in front of the head.
- **Driver disk** on its edge behind the ratchet's shaft, in front of 15/32 and 1/2, in the middle between the label of 7/16 and the finger cutout. It is 0.4 mm further from the shaft than the sockets left of it, for a thicker wall in the lid. It is the tallest thing in the case, so it does not go near the hinges.
- **Finger cutout** across the ratchet's shaft and neck, right of 9 mm and the disk: 24.9 mm wide, 9.9 mm behind the shaft and 18.7 mm in front of it. It is only in the bottom. Its front and rear rims are rounded outward with a radius of 2 mm; at the sides there is no room for that.

The layout keeps room for plain labels in Arial of 4 mm, as in its picture: the extender's 1.5 mm behind it, that of the disk 1.0 mm, and the adapter's right of it, 3 mm in front of its middle. What is engraved fits in that room and looks different: [the labels](#the-labels).

## What was squeezed

| | was | now |
|---|---|---|
| Walls between voids, and to hinges and clasp | 2.0 mm | 1.5 mm |
| Wall at the back, next to the bevels | 2.0 mm | 1.5 mm |
| Room around labels | 1.0 mm | 0.47 mm |
| Font size of the labels | 4.5 mm | 4.0 mm |
| Front labels to the outside | 2.0 mm | 1.7 mm |

At the back, voids stay 0.5 mm further from the bevels than that and 1.1 mm further from the hinges, so that the pockets in the lid stay out of the walls it has there. More would thin the lid between 13/32 and 7/16.

Voids stay 2.8 mm from the outside at the front and the sides: 1.2 mm for [the ledge](#the-case-in-3d) and 1.6 mm of wall. The row with 15/32 to 9/16 and the extender is full then, and so is the space between the ratchet's head and 8 mm.

The middle hinge is exactly in the middle.

## Heights

The lid is 13 mm and the bottom 30 mm, 43 mm together. In mm:

| | Void above the parting plane | Lid above it | Bottom below it |
|---|---|---|---|
| Ratchet | 10.15 | 2.85 | 8.2 |
| Driver disk, on its edge | 10 | 3.0 | 4.8 |
| Sockets and 12-points | 8 | 5.0 | 16.5; 11.8 for 15 mm |
| Extender | 8.75 | 4.25 | 21.3 |
| Adapter, on its end | 7.75 | 5.25 | 11.55 |
| Finger cutout, only in the bottom | – | – | 15.0 |

The parting plane is the bottom's face; the lid's face is 2.5 mm above it, so the pockets in the lid are 2.5 mm less deep than the first column says.

Sockets stick out 2 mm less than in the larger case (`grab`). How much wider their pockets in the lid have to be, for the lid to turn, goes with the square of that: 1.9 mm instead of 2.9 for 13/32, the worst one.

## The case in 3D

![The case](case/grid/case.png)

`grid_case.py` builds it with the hinges, latch and checks of `full_case.py`, and writes `bottom.stl`, `lid.stl`, `latch.stl`, `plate.3mf` and [the labels](#the-labels) to `case/grid/`. Print them as those of [the larger case](README.md#the-whole-case).

**`plate.3mf`** has all three parts on one plate, and the barrels of the lid's hinges as modifiers with 100% infill, as in [test-3](tests/test-3/README.md). They are set already: nothing to do by hand. Everything else, like walls, infill and material, is up to the slicer.

- OrcaSlicer 2.3.2 opens it that way and fills the barrels. Bambu Studio's source reads the same settings, but the file was not opened in it.
- The parts take 251.5 × 217 mm of a bed of 256 × 256. On the X2D only the main nozzle gets everywhere; the other one misses 20.5 mm at the side.

```
uv run --all-groups grid_case.py            # build and check
uv run --all-groups grid_case.py labels     # only what is engraved: labels*.svg, lid_art*.svg, and a picture of both
uv run --all-groups grid_case.py draw       # case.png, sections.png, top.png, labels.png, fingers.png and fingers_top.png
uv run --all-groups grid_case.py place      # turn the spring fingers to where they fit, after a change of the layout
uv run --all-groups grid_case.py rounding   # how far the edges can be rounded, and what limits them
```

251.5 × 83.5 × 43 mm. The bottom is flat, without gridfinity feet.

**The latch** is the long one, `LongLatch` in `latch_catch.py`. [Its test print](HINGE.md#test-print-of-the-latch-alone) works well; `latch.stl` is the same file. The larger case is too low for it and has a shorter one.

**Spring fingers** in the pockets of all sockets and of the adapter keep them from rattling, four in each: [FLEXURE.md](FLEXURE.md). They were chosen after three test prints, and that of the adapter is not printed yet. Sockets go in hex side up, on a flat floor, so they drop in however they are turned. Print the bottom in PETG with a 0.4 mm nozzle: the gaps around the fingers are 0.28 mm.

**All outside edges have a radius of 4 mm,** the upright ones too. Around the underside and the top the arc starts at 60° on the bed, not level with it, so it prints without support. More would fit on the upright edges, 8.1 mm (the outer hinges), and around the top, 7.0 (the extender). Around the underside 4.3 is the most: the slots of the fingers in the 15 mm pocket, and almost the same in those for 1/4 12-point, 4 and 6 mm.

**The labels are laser engraved,** so the bottom is printed with a smooth face and the lid has no relief over them: [see below](#the-labels).

**Air and a shadow line** (`shadow_line.py`). Between the faces of the halves there is 2.5 mm of air. Along the front and the sides, the lid has a rim that reaches down in front of a ledge around the bottom. The halves only touch at two pads of 9 mm wide beside the latch, along the rear bevel and at the hinges, so a print that is slightly warped still closes.

| | |
|---|---|
| Ledge | 1.2 mm wide, 1.7 mm below the bottom's face |
| Rim | 0.9 mm thick at its end, 0.3 mm from the step in the bottom; from 0.2 mm above the bottom's face it widens at 45° up to the lid's face |
| Shadow line | 0.5 mm high; the rim lands on the ledge when the lid is pressed down that far |

Rim and ledge end 1.5 mm before the hinges' axis, so they do not show from behind. Around the rear corners the line would have to be 5 mm high, or dip, because the lid goes down there when it opens. In the lid, a wall remains along the rear bevel only. It lies on the bottom, so no gap shows at the back. There is none around the hinges: they close that gap themselves. If it strains the hinges, `back` in `shadow_line.py` opens it.

![The bottom from above](case/grid/top.png)

**Put the lid on while the case is empty.** It goes on at 30°, and 15° forward of straight down: the 13/32 socket would be in its way.

**Clearances**

| | |
|---|---|
| Hinges, all three, over the lid's whole way | 0.125 mm at the sides, as designed; the cones touch their hollows |
| Tools to the lid while it turns | 0.125 mm at the extender's shoulder, where there is 0.25 mm in all; about 0.25 mm around the others |
| Walls in the bottom, between pockets and to the outside, hinges and latch | 1.5 mm |
| The same, beside the ledge | 1.6 mm |
| Walls in the bottom, from the fingers' slots to each other, to pockets, hinges and latch | 0.8 mm. Slots that would be closer to each other are joined |
| The same, to the outside, and below them | 1.2 mm and 2.0 |
| Walls in the lid, to the outside, hinges and latch | 2.6 mm |
| Walls in the lid, between pockets | 1.1 mm or more, the least between 13/32 and 7/16 |

Pockets in the lid are wider at the front, so that the tools clear them while it turns. Their thin walls are only that thin at the lid's face. The chamfers around those pockets are 1.0 mm, not 1.5. The block of small metric sockets is 0.7 mm further from the front than the others, because its last label is in the rounded corner.

Printed in Bambu Lab's PLA Basic, beige, on smooth PEI; no results here yet. The hinges are those chosen after [test-8](tests/test-8/README.md). The latch stays as it is.

![Sections](case/grid/sections.png)

## The labels

![The labels](case/grid/labels.png)

`grid_labels.py` draws them for a UV laser with a field of 170 × 170 mm. They follow the pockets and never move them. All sizes, the font and the laser's field are settings, in `Labels`. Not engraved yet: try settings and a flag at a pocket's edge on a spare print first.

- **Flags.** Each label is a dark flag that starts at its pocket, with the text left out. Before, a label between two pockets was as far from the one as from the other. There is 0.78 mm or more to the next pocket. The extender's flag is loose: nothing else is near it.
- **Text.** Digits are 2.3 mm high, 2.9 before: that is what fits between two pockets, with the flag's edges. `mm` is smaller than the size.
- **Font.** Atkinson Hyperlegible Bold, in `fonts/` with its licence. Of seven fonts, blurred at the same height, it and Overpass keep digits like 6 and 8 furthest apart. The choice is still open: `font` takes any file in `fonts/`.
- **12-points** have a pictogram of 4 mm next to their flag.
- **Over the edge.** Flags go 0.3 mm over the edge of their pocket, so that none falls short of it when the engraving is a bit off.

**Three places under the laser.** The case is longer than the field. The beam leans away from the middle of the lens, so what goes over an edge falls to the pocket's floor, out of focus, as long as the flag is on the side of the pocket that faces the lens. The places are chosen for that. A pocket's wall gets 8% of what the face gets at most, and at 22 of the 35 labels nothing. With one place left and one right, in the middle of the depth, that would be 25%. This takes a focal length of 254 mm, usual for such a field.

| File in `case/grid/` | Middle of the lens, from the front left corner of the case | Labels |
|---|---|---|
| `labels_front_left.svg` | 77.5 mm to the right, 5 mm in front of the case | 15 to 9 mm |
| `labels_right.svg` | 205 mm to the right, 5 mm in front of the case | 8 to 4 mm, 12-points, 1/2 to 9/16, adapter, extender |
| `labels_back_left.svg` | 84 mm to the right, 60 mm behind the front | 5/32 to 15/32, driver disk |

Each file is a page as large as the field, with the lens over its middle, and has four layers:

- **Black, `labels`:** the flags, to be darkened.
- **Blue, `letters`:** the text in them and the opening of the pictograms. Leave it out and they stay bare plastic. Or whiten them, with settings of their own: some plastics turn white before they turn dark. Never with the settings of the flags, or the text is gone. The two layers touch and do not overlap. White on beige is little: at best 1.2 times the contrast of bare letters.
- **Red, `guides`:** to line things up, do not engrave it. A ring of 1 mm wide inside the pocket of each socket that gets a label there, 0.3 mm from its edge. The other tools have none. When all is in line, there is an even 0.3 mm around every ring. All are whole but that of 1/2, cut off by the end of the field. They are where they belong at the height of the face, as on a picture in the laser's software. Light that the laser shines into a pocket lands on its floor, 13.5 mm lower, and is off there, away from the middle of the lens: 4 to 6 mm in the furthest pockets. Then only look at where it crosses the edge.
- **Green, `outline`:** thin lines for the frame of the field and the outside of the case, not to engrave either.

`labels.svg` has all labels on one page as large as the case.

Focus on the bottom's face. The ears of the hinges stand 4 mm above it.

## The top of the lid

![The top of the lid](case/grid/lid_art.png)

`grid_lid.py` draws the tools as they lie in the case, seen from above, for the same laser. Real sizes, from `inventory.py`. All settings are in `Art`. Not engraved yet.

- **Sockets filled, the rest outlined**, with lines of 0.8 mm. The openings of the sockets are the real ones, so they also show which are 12-points.
- **Labels** are flags as on the bottom, but with 0.6 mm of bare plastic between socket and flag. What is outlined has plain dark text, with 0.2 mm or more between its letters.
- **In the middle** of the lid's flat top: 2.3 mm further back than the tools below it. The edges start to round 1.05 mm from it.
- **Two places under the laser.** Only the ratchet, 192 mm long, does not fit in the field. It is split between shaft and neck, with 1 mm of bare plastic there and corners of 1.5 mm, so that it does not show when the two are 0.3 mm off. All other things are engraved in one go, each with its own label.
- The ring in the ratchet's head is a guess: its knob is not measured.

| File in `case/grid/` | Middle of the lens, from the front left corner of the case | Things |
|---|---|---|
| `lid_art_left.svg` | 80 mm to the right, 41.75 mm behind the front | 15 to 9 mm, 5/32 to 1/2, driver disk, the ratchet's shaft |
| `lid_art_right.svg` | 171.5 mm to the right, 41.75 mm behind the front | 8 to 4 mm, 12-points, 17/32, 9/16, adapter, extender, the ratchet's head |

The files have the same four layers as [those of the labels](#the-labels). `letters` only has the text in the flags; the openings of the sockets stay bare. The hinges are at the top of the page.

The guides are 1 mm wide too, with 0.3 mm of light when all is in line. **Engrave the left part first:**

1. **Left:** the guide follows the edge of the lid's flat top, in both corners and along the front and the back. A printed edge can be 0.1 or 0.2 mm further out than drawn, so look for the same gap at the front, the back and the left.
2. **Right:** the guide follows the inside of the ratchet's handle, engraved by then, over 64 mm, and the two corners of the flat top. If they do not agree, go by the handle: there the two parts meet.

`lid_art.svg` has everything on one page as large as the lid.

## Tried and dropped

| Variant | Result |
|---|---|
| Adapter right of there, between the ratchet's head and 5.5 mm (commit d1b1ab1) | a finger cutout of 29.8 mm wide, but voids only 2 mm from the outside |
| The four largest imperial sockets on a slanted line from large to small (commit 3324665) | fits, but 15/32 to 9/16 is then out of order |
| The four largest from small to large with their front edges in line (commit 02f4d4d) | fits, but less room behind the shaft, and 15/32 is not between 13/32 and 7/16 |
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
| Labels: a star around each 12-point pocket | against the pocket's edge it looks bad when it is 0.3 mm off, and 0.5 mm away from it the pockets would have to be 3.3 mm apart instead of 2.0 |
| Labels: outlines around metric, inch and 12-points, with titles | fits, but does not look right |
| Labels: a thin ring around each pocket, as part of its flag | only 0.33 mm of bare face between one and the next |
| Lid: everything filled | the ratchet's handle and the extender take over |
| Lid: everything in lines | looks like a technical drawing |
| Lid: at 67% of the size, for one place under the laser | not above the tools any more, with wide empty edges |
| Lid: flags that touch their socket | need light in between: the shapes run together |
| Labels: no units, or `mm` as large as the size | units are wanted; large ones make the flags of 5.5 and 4.5 mm wider than their pockets |
