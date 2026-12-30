# Hinge: why it drags when far open

29 December 2026. About the drag felt on [test-3](tests/test-3/README.md): a hint from 60°, most at 75 to 80°, then the same until fully open. **Printed since: [test-5](tests/test-5/README.md#concluded). The cones are too high, mostly on the side that faced the bed; the crease, the edge of the ear and the snap are not the main cause.** What is below was written before that. Chosen so far: [a lower crease](#chosen-a-lower-crease-between-cone-and-barrel). It is in the code of the 2 x 6 case, but not printed.

## Chosen: a lower crease between cone and barrel

![The crease](case/hinge_drag/crease.png)

**The idea:** the crease where the cone meets the barrel prints a bit thick, and the edge of the ear, right next to it, rubs on that.

- **Fact:** the ear's edge has 0.07 mm of room to the cone there, and 0.125 to the barrel.
- **Model:** a clean rounding does not reach it: a radius of 0.2 mm fills only 0.016 mm of so wide a corner. A blob or a layer step of 0.07 mm does.
- **Model, drag:** with a blob on the side that faced the bed there is little drag up to 30°, and it rises from about 45° until fully open. With one all round, the lid drags about as much closed. So it fits partly, like the two suspects below.

**The change:** `crease=0.125` in `Hinge`: a round groove at the foot of the cone, around the ear's edge.

| | Before | After |
|---|---|---|
| Room at the ear's edge | 0.07 mm | 0.125 mm |
| Snap of the flats, hold closed and open, play in the model | | same |
| Highest stress in the crease, for the same push on the cone | | 4 to 18% lower, if the old crease prints with a radius of 0.1 or 0.05 mm |
| Overhang | 46° | up to level in a strip of about 0.15 mm around the cone's foot. `grid_case.py` warns about 0.9 mm² |

- **Why round:** a first version cut a square step there. That sharp corner raised the highest stress by 6 to 11%, just where the barrels snapped in test-1.
- **Stronger still, not chosen:** a rounding of 0.3 mm in the crease and a chamfer of 0.15 mm on the ear's edge instead. Stress in the crease 26 to 37% lower, hold closed 1.09 mm instead of 1.14. It needs a new bottom too.
- **How the stress was calculated:** 2D finite elements, a cut lengthwise through cone and barrel. It compares shapes, and says nothing about layers.

It is off by default and set in `grid_case.py`, so the latch does not get it. `case/grid/lid.stl` and `bottom.stl` are still the old ones.

The ear's edge around the hollow is rounded too, by 0.3 mm (`ear_round`). In the model the closed hold goes from 1.14 to 1.13 mm; the snap, the hold when open and the play stay the same.

## Best fit so far: the cone is not round, and neither is the hollow

![Tall cone, narrow hollow](case/hinge_drag/ellipse.png)

- **Model:** a cone that printed too tall, in a hollow that printed too narrow from front to back. Closed, they miss each other. The lid turns the cone's tall direction towards the hollow's narrow one, which it reaches at 90°.
- **Fits:** no drag up to 30 to 45°, a quarter of the most at 60°, then it flattens out. **Does not fit exactly:** at 75° it is at 60% of the most, and it is only nearly level from 90°.
- **It takes both.** A tall cone alone starts at 30°. A wide cone drags when closed.
- **Size needed:** about 0.1 mm per side at the wide end of the cone, and 0.07 mm at the hollow. If only the underside of the cone sticks out, it fits as well, with 0.14 mm.

What could cause it. The hinge's axis lies flat when printed, so heights come from the layers, and widths from the path of the nozzle:

- **Cone too tall:** its underside leans 45° and can sag. And the corners of the layers stick out by up to 0.07 mm at the top and underside, not at the sides.
- **Cone narrower:** the X-Y contour compensation of -0.02 mm in test-3 takes 0.04 mm off its width, and nothing off its height.
- **Hollow too narrow:** tight inside curves tend to print small, because the plastic gets pulled inward. The compensation of test-3 works against this.
- **Not the cause:** the files, where both are round, and shrinkage: 0.2% of 6 mm is 0.01 mm.

**Being tested:** [test-5](tests/test-5/README.md) has fourteen pairs to tell the causes apart, this one, the crease, a sagging underside, cones that are too tight, and damage from clicking on.

What would help, if this is it (drag far open, in the model):

| | Drag | Lid gives when closed, 5 N per hinge |
|---|---|---|
| Cones of 87° | 90% less or more | 0.07 instead of 0.035 mm |
| 0.125 mm off the ear, behind the slot | 5 to 45% less | about the same |
| **Cone made flatter: 0.05 mm less per side in height only** | 90% less or more | 0.04 mm |

## Two earlier suspects

### 1. The rear edges of lid and bottom: ruled out

On the print these edges are visibly clear of each other. So the calculation below, with its assumed layers, does not hold for this print, and option A is off.

![Where they are, and what a trim does](case/hinge_drag/edges_3d.png)
![The same, cut square to the edge](case/hinge_drag/edges.png)

- **Fact, from the printed files:** beside the hinges, the edges of lid and bottom both end exactly on the axis. They touch at every angle, with 0.00 mm of room, along about 32 mm in test-3 and 200 mm in the 2 x 6 case. The checks only look for overlap, so they pass it.
- **Model:** printed in layers of 0.2 mm, each edge sticks out by up to 0.08 mm. Then they push the lid up and to the rear, against the ears: 0 to 0.06 mm at 60°, up to 0.09 near the end. That depends on how round the edges print.
- **Fits:** it can start late, around 60°. **Does not fit:** it keeps rising until the end. If the edges wear or crush, it would level off, but that is a guess.

### 2. The underside of the cones

![Cones and calculated drag](case/hinge_drag/cause.png)

- **Fact, from the model:** closed, the part of the cone that faced the print bed lies in the open slot and touches nothing. It turns under the ear behind the slot from about 26° on.
- **Model:** if that side sags by 0.1 mm, the drag rises, levels off at 75° and stays within 6% of that. After that no more of it comes out of the slot.
- **Fits:** the levelling off. **Does not fit:** it should be well noticeable at 45° already. No variant tried started as late as 60°.

### Ruled out by the model

- **Only more contact between cone and ear,** the earlier suspicion. A cone that is too thick all over drags about as much closed as fully open, within 10%.
- **The weight of the lid.** It tips over at about 63°, but from there on it helps to open.
- **Anything else touching.** Apart from cones and edges there is 0.12 mm of room from 30 to 80°, which only closes towards the stop.

## Options

![Options](case/hinge_drag/options.png)

| | Now | A. Edges 0.4 mm off | B. Cone 0.1 mm off, in the slot | C. Ear 0.1 to 0.15 mm off, behind the slot | D. Cones of 87° |
|---|---|---|---|---|---|
| Drag far open, if it is the edges | | gone | little change | little change | little change |
| Drag far open, if the cones sag | | no change | 60 to 95% less | 0 to 10% less; 80% if only the wide part of the cone sags | 35 to 80% less |
| Lid gives when closed, at 5 N / 20 N per hinge | 0.04 / 0.11 mm | same | same | 0.04 to 0.06 / 0.11 | 0.06 / 0.15 |
| Lid gives when open, at 1 N | 0.02 mm | same | 0.08 mm | 0.01 to 0.04 | 0.02 |
| Snap of the flats, in the model | 0.27 mm | same | same | same | same |
| Hold closed / open | 1.14 / 3.63 mm | same | 1.14 / 3.49 | 1.06 to 1.01 / 3.63 | 1.14 / 3.58 |
| Stress in the ear, same pull | | same | same | up to 10% more | same |
| Ear at its thinnest, behind the slot | 0.9 mm | same | same | 0.76 to 0.69 | same |
| Overhang of the flats / round of the cones | 45 / 46° | same | same | same | 45 / 46.5° |
| New parts | | lid and bottom | lid | bottom | lid |

- **A was 0.2 mm at first, as drawn.** That is too little: in printed layers it leaves about 0.03 mm of room. With 0.4 mm it is 0.10 to 0.18 mm from 30 to 75°, and 0.03 at 90°, where the bevels close in on each other anyway. The halves then rest on 1.1 mm along the rear, not 1.5.
- **B does well partly by construction:** it takes material off exactly where the model lets the cone sag.
- **B and C need a gentle ramp** at the end, so that no step runs under the ear.
- **C does less than hoped:** nearer the axis cone and ear still touch, and a sagging cone still drags there.
- **D** also makes the closed lid turn about 40% lighter, but the closed lid then rests even more on the points of the cones. If those print blunt, there is more play. It needs the check for 46° in `grid_case.py` to allow 46.5°.
- **The latch of the 2 x 6 case** sets its own cone angle, so D does not change it. B or C would be new settings of `Hinge`, and those have to be off for the latch.

## How sure this is

- The ears are 3D finite elements in solid PLA (2800 MPa), friction 0.3, with a rigid cone. A coarser mesh gave up to 20% more drag. So compare the options with these numbers, and do not read them as forces.
- How much a print sags, and how round its edges are, was assumed, not measured.
- The "gives" row assumes points that print sharp. With cones 0.02 mm too thin it is 0.10 mm at 1 N, and 0.13 mm for D.
- The scripts are not kept here.
