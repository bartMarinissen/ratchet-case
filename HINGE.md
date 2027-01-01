# Hinge: where the design stands

27 December 2026

The case gets a snap-in lid hinge of two printed parts, with no pins or screws. An earlier version of the flush hinge was printed and [broken on purpose](#break-test-the-slot-moved-forward); version L is the answer to that. It was printed and broken as well, and its slots held. There are two designs, and a study:

- **Flush hinge, version L: the one to use.** Nothing sticks out, and the lid opens to 105°. Everything below is about this one, unless it says otherwise. Model: `hinge_flats.py`.
- **[One flat on each cone](#study-one-flat-on-each-cone): a study** with more of the ear on top of the cone. One version was printed, for [test-4](tests/test-4/README.md): closed, it holds about as much as version L, in PLA. Model: `hinge_one_flat.py`.
- **[Hinge that sticks out behind](#second-option-a-hinge-that-sticks-out-behind): the second option**, for when the lid has to open to 180° or more. It sticks out 4 mm or more. Model: `hinge_behind.py`.

## How it works

- The lid has a solid knuckle with a cone on each end. The cones turn in hollows in two ears on the bottom.
- A slot leads into each hollow. Each cone has two flats, so it fits the slot only with the lid held at the **insertion angle**. At any other angle it is too wide.
- The **slot angle** is how far the slot tilts forward or backward from straight up.
- Two snaps let go together at the end: the flats squeeze through the tapered slot, and the cone points run through grooves that get shallower.
- The bevelled rear edges of lid and bottom meet when the lid is fully open, and stop it.

![Current hinge, as in the code](case/hinge_test_flats/hinge.png)

## Settled, flush hinge

| | |
|---|---|
| Diameter | 8 mm |
| Rim (ring of ear around the cone) | 0.9 mm |
| Ears | closed, fully round at the back |
| Snap of the flats | 0.3 mm, both sides together |
| Snap of the points | 0.1 mm, both together |
| Both snaps start | 3.2 mm before home, 80% of the radius. In the printed ones the flats started at 3.3 mm and the points at 2.0 |
| Radial clearance | 0.25 mm |
| Side clearance | 0.125 mm |
| Cones | 87° in a 90° hollow, no clearance; flats at full width, 2.9 mm |
| Chamfer on the cones | on the edge that hangs lowest in the print: 1.2 mm wide and 0.3 mm deep at the ear, nothing at the point. [Why](HINGE_DRAG.md) |
| Opening angle | 105° |
| Rear bevels | even, 52.5° on lid and bottom |
| Slot angle | 15° forward |
| Slot width | 2.9 to 3.0 mm: 44° of the ear's outside, 59° of the edge of the hollow |
| Insertion angle | 30° |
| Overhang | at most 45° on everything that snaps, bears or holds (46.5° on the round of the 87° cones, and almost 50° on their chamfer); bottom printed upright, lid upside down |

## Break test: the slot moved forward

Of all ways to force the hinge, opening the lid too far is the weakest. In the version before this one (slot 10° backward, bevels 45° and 60°) that broke the rear corners of the slots.

**Result: it worked.** Version L was printed and tested:

- **Opened too far on purpose,** the barrels that hold the cones snapped, the lid's knuckles, and not the slots. So the part that was made stronger is no longer the weakest. To make the hinge stronger still, the knuckle is next.
- **With 100% infill in and around the barrels,** as in [test-2](tests/test-2/README.md#observed), it broke outside of the hinge, in PETG and in PLA: along the layer lines where that infill ended.
- **Pulled straight up while closed,** it held fine. That was the open question, because this version gives up hold there. Measured since: [19 kg on one hinge](tests/test-4/README.md), in PLA.
- **Everything else** worked fine too.

Why the corners broke, and what version L does about it:

- **Why there:** the lid then turns on the outer edge of its rear bevel, which pulls the cones out square to the bevels: to the rear and 30° up in that version. The slot's rear corner was only 22° further round the ear, and the edge of the cone reached 5° past it.
- **Slot forward:** in version L that corner is 40° from the pull, and the edge of the cone stays 20° short of it.
- **Even bevels:** the closed lid hides a forward slot anyway, so the bevels need not differ. The lid now turns on an edge further from the axis, 6.6 mm instead of 5.7, so the same force on the lid pulls 14% less on the hinges.
- **Hold when closed matters less** than was thought before, so the insertion angle can be small.

### As far forward as goes without cutouts

A slot that leans forward can ask for two cutouts to get the lid on. Both are ugly, and L has neither:

- **Openings in the lid's rear wall,** above the ears. They are needed once slot angle + insertion angle passes 103° ([below](#first-comparison-even-bevels)). In L that is 45°.
- **A groove in the bottom,** in front of the hinge, where the round knuckle comes in. At 15° the room it has anyway is just enough. Further forward the model puts a flat on the knuckle instead (`Hinge.knuckle`), parallel to the slot, that passes the edge with 0.1 mm of room (`way_in_gap`).

What sets the limit is the overhang. The flats of the cones snap and hold, so they may lean 45° at most, and they lean by slot angle + insertion angle. *Rear corner* and *foot of the ear* are the highest stresses there, for the same force on the lid opened too far, compared with the version that broke:

| slot | insertion | rear corner of the slot | foot of the ear | flat on the knuckle | flats overhang | hold closed | hold open |
|---|---|---|---|---|---|---|---|
| 10° back (broke) | 55° | | | none | 45° | 2.7 mm | 2.6 mm |
| **15° forward (L)** | 30° | **half** | **30% less** | none | 45° | 1.0 mm | 3.7 mm |
| 20° forward | 25° | 55 to 60% less | 35% less | 0.1 mm | 45° | 0.7 mm | over 4 mm |
| 25° forward | 20° | 60 to 65% less | 35% less | 0.2 mm | 45° | 0.5 mm | over 4 mm |
| 30° forward | 15° | 70% less | 40% less | 0.4 mm | 45° | 0.4 mm | 5.8 mm |
| 35° forward | 10° | | | 0.6 mm | 45° | 0.3 mm | 5.8 mm |
| 60° forward | 55° | over 80% less | half | none, but both cutouts | 65° | 2.7 mm | 5.4 mm |

- **Why not further than 15°:** each degree further forward then costs a degree of insertion angle, and with it hold when closed. At 30° forward only 0.4 mm is left.
- **What L gives up is the hold when closed:** 1.0 mm instead of 2.7. The closed lid is only 30° from where it goes on, so in the model a hard pull up at the hinges can unsnap it. On the print, a pull straight up was no problem.
- **The snap** takes 5 to 10% more force and strain than before: the rear half of the ear does more of the bending.
- **Put the lid on while the case is empty.** It goes on at 30° and 15° forward of straight down, so one or two sockets at the back are in its way. Once on, it turns freely with all tools in.
- **The tip of the hollow** has the highest stress in the calculation, about the same as before. It is a sharp point there, which exaggerates it, but look there first if an ear breaks.

### Hold when closed, by the tilt of the flats

With the slot at 15° forward, only the insertion angle is left to choose. It sets how far the cones' flats tilt when the lid is closed, and with that both the hold and the overhang. *Reach* is how far a 0.2 mm layer of the cones sticks out past the one below, at worst.

| insertion | flats overhang | reach | hold closed | hold open | opening in the lid's rear wall |
|---|---|---|---|---|---|
| 20° | 35° | 0.29 mm | 0.6 mm | 3.7 mm | none |
| **30° (L)** | 45° | 0.34 mm | 1.0 mm | 3.7 mm | none |
| 40° | 55° | 0.38 mm | 1.7 mm | 3.7 mm | none |
| 105° | 60°, the other way | 0.52 mm | 0.7 mm | none | 1.9 mm |

- **Where the hold comes from:** the cone is as wide as the slot, 58°. So only with an insertion angle of about 60° is a closed cone completely past the slot; at 30° half of it still lies in front of it.
- **30° is the most with flats that lean 45°.** Only the lid changes with the insertion angle, so 40° can be tried with a new lid alone.
- **Tilting the flats the other way does not work.** At 60° they line up with the slot at 105°, where the lid is fully open: it would come off just where it gets forced, and the lid would need openings in its rear wall again. At 45° they never line up, so the lid would not go on.
- **Slot and flats 0.4 mm off-centre** would add about 0.2 mm of hold. Not used: it moves the slot's rear corner back towards the pull that broke it.

**Still over 45°,** because of the even bevels: two strips less than 0.5 mm wide that lean up to 51°, on the outside of the ears and on the knuckle, each right beside the bevel. They touch nothing.

The stresses are calculated with 3D finite elements, for solid material without friction, and not tested. They only compare versions. For the one that broke they put the highest stress at the foot of the ear and the tip of the hollow, not at the corner that broke: that one is loaded mostly in shear along the print's layers, which are weaker than solid material. The script is not kept here. The hold did not foresee the break either: it takes the ears as rigid. And neither says anything about the knuckle, where L broke: the stresses are those in an ear, with a rigid cone.

## How the angles were chosen

### First comparison, even bevels

*Hold* is how far an ear has to open before the cone gets out by the easiest route. It compares versions and is not a force. The holds on this page were calculated in coarse steps, and are up to about 0.15 mm too low: with finer ones, version L has 1.1 mm closed, not 1.0. *Overhang* is that of the flats when the lid is printed upside down.

| slot angle | insertion angle | opening angle | overhang | hold closed | hold fully open |
|---|---|---|---|---|---|
| 30° forward (first version) | 15° | 110° | 45° | 0.4 mm | 5.8 mm |
| 12° backward | 15° | 100° | 3° | 0.5 mm | 2.9 mm |
| 12° backward | 57° | 100° | 45° | 2.8 mm | 1.9 mm |
| 7° backward | 52° | 110° | 45° | 2.6 mm | 2.8 mm |
| straight up | 45° | 110° | 45° | 2.1 mm | 2.9 mm |

These are from before the break test. In all five the slot is hidden when closed and the lid's rear wall needs no notches.

![Four of these versions, closed, going in and fully open](case/hinge_test_flats/backward_slot.png)

What limits the choice:

- **Closed hold** depends mostly on the insertion angle. At 15° the closed lid is almost lined up with the slot, whatever the slot angle.
- **Overhang** stays at 45° or less only if slot angle + insertion angle (backward counts as negative) is at most 45° or at least 135°.
- **Notches** in the lid's rear wall are needed once that sum passes 2 × the lid's bevel angle minus 2°, because the ears then pass through the wall ([drawing](case/hinge_test_flats/why_notches.png)). With even bevels that is the opening angle minus 2°. Taking more off the lid and less off the bottom raises it by 2° per degree.
- **Hiding the slot** limits the backward tilt to about 7° at 110° opening, or 12° at 100°, with even bevels.

`hinge_study.py` maps all slot and insertion angles at 110° ([map](case/hinge_test_flats/study.png)). Its hold figures, and "held at other angles" in the checks, only count pulling along or near the slot. They overstate the hold: use `hinge_escape.py` for that.

### Wider study, with the opening angle

Requirements: the slot is hidden when closed, and the lid opens 95° to 120° (more does not allow a flush hinge). Only the hold closed and fully open count. `hinge_sweep.py` covers the three angles, `hinge_ideas.py` new ideas, `hinge_picks.py` checks the versions at 105° opening:

| at 105° | slot | insertion | bevel lid / bottom | flats overhang | slot seen | hold closed | hold open | ears steeper than 60° |
|---|---|---|---|---|---|---|---|---|
| G | 8° back | 53° | 52.5° / 52.5° | 45° | 0.21 mm | 2.7 mm | 2.7 mm | 0 mm² |
| **L (chosen)** | 15° forward | 30° | 52.5° / 52.5° | 45° | 0 | 1.0 mm | 3.7 mm | 0 mm² |

![Both versions](case/hinge_test_flats/picks.png)

Both pass every check and need no notches. The 0.21 mm of G is a glimpse through the gap between lid and ear.

- **Narrower flats are ruled out.** They would raise the closed hold to about 3.5 mm, with a thinner cone.
- **Hiding the slot** also limits the insertion angle, to 70° to 80° at any opening angle: beyond that the lid's pocket uncovers the slot.
- **Closed hold** stops growing at about 60° insertion; after that only a narrower slot helps. The thinner cone is weaker, which the hold does not show.
- **Opening further** improves the open hold and costs nothing in closed hold.
- **Uneven bevels** work both ways: less off the lid hides a slot that leans further back, more off the lid saves notches with a forward slot. Less off the lid makes the undersides of the ears flatter, so harder to print.
- **Forward slots** leave the lid a thin rear edge, and the ears show from behind.
- **Off-centre flats** halve the length of the overhanging flat, from 1.6 to 0.8 mm, for slightly less hold. Only of use with a forward slot.

## Tried so far

| Version | Printed? | Result |
|---|---|---|
| `hinge.py`: 9 mm, slot at the rear, lid in at 80° | yes | snapped together well |
| `hinge_c_ears.py`: open C-shaped ears, nine variants from `hinge_variants.py` | yes | all snapped, but the ears printed badly and looked bad |
| Closed 9 mm ears, slot straight up, lid in at 45° (`six_pairs.stl`) | no result yet | replaced by the 8 mm version |
| `hinge_flats.py` with the slot 10° backward and uneven bevels | yes | forced past its stop, the slots' rear corners broke |
| `hinge_flats.py`, version L: slot 15° forward, the current design | yes | forced past its stop, the barrels that hold the cones snapped; the slots held. Fine otherwise, also when pulled straight up while closed. On its own, closed: [held 19 kg in PLA, an ear broke at 20.5](tests/test-4/README.md) |
| `hinge_one_flat.py`: slot 42° forward, lid in at 30°, opens 115° | yes, one hinge on its own | closed: [held 18 kg in PLA, slipped out whole at 19](tests/test-4/README.md) |

## Study: one flat on each cone

Model in `hinge_one_flat.py`, output in `case/hinge_test_one_flat/`. **The versions below are not printed.** One that goes in at 30° was, for [test-4](tests/test-4/README.md). Version L above is still what the cases have.

The aim is as much of the ear on top of the cone as possible, against pulling the lid up or opening it too far. The slot runs from the cone's one flat, low and in front, to where it touches the hollow, high and at the rear.

Limits on the angles:

- **Lid not cut any further than in L:** slot + insertion angle at most half the opening angle, so 52° when it opens 105° and 57° at 115°.
- **Flat on the other side** (`rear_flat`), high and at the rear: it faces down when printed, so slot + insertion angle is at most 45°. Opening further does not help there.
- **Barrel (the lid's knuckle) whole:** slot at most 15° forward. Further forward it needs a flat to pass the edge in front of the hinge.

The versions go in at 15°, with the slot as far forward as that allows. The flat is 1.2 mm from the axis. "Barrel" is how much is cut off it.

| Slot, forward | Opens | Hold closed | Hold fully open | Barrel |
|---|---|---|---|---|
| 37° | 105° | 0.7 mm | 3.6 mm | 0.7 mm |
| 42° | 115° | 0.7 mm | 5.8 mm | 0.9 mm |
| 15° | 105° | 0.6 mm | 2.1 mm | whole |
| 15° (L, two flats, in at 30°) | 105° | 1.0 mm | 3.7 mm | whole |

- **Slot at 15°** fails one check: from behind, 0.04 mm of the slot shows above the ear when closed.
- **Tried and dropped:** insertion at 0° (closed, only the snap holds the lid), the flat at the rear (little holds the closed lid down), and a second, slanted flat (takes away the round part of the cone that lies against the ear when closed).

**The two flats of L at other angles,** none of which cut the lid further. "In the way" is the contact in sight from where a cone is pulled to, per cone: straight up when closed; when forced past fully open, half the opening angle back from that.

| | Opens | Slot, forward | Insertion angle | Overhang | Hold closed | Hold fully open | In the way, closed | In the way, fully open |
|---|---|---|---|---|---|---|---|---|
| **L** | 105° | 15° | 30° | 45° | 1.0 mm | 3.7 mm | 1.4 mm² | 5.6 mm² |
| | 105° | 0° | 52° | 52° | 2.7 mm | 2.7 mm | 2.0 mm² | 4.4 mm² |
| | 105° | 15° | 37° | 52° | 1.4 mm | 3.7 mm | 1.4 mm² | 5.5 mm² |
| | 105° | 30° | 22° | 52° | 0.6 mm | 5.8 mm | 1.1 mm² | 6.2 mm² |
| | 115° | 15° | 42° | 57° | 1.8 mm | 4.0 mm | 1.5 mm² | 5.8 mm² |
| | 115° | 30° | 27° | 57° | 0.8 mm | 5.8 mm | 1.2 mm² | 6.3 mm² |
| One flat | 105° | 37° | 15° | none | 0.7 mm | 3.6 mm | 3.0 mm² | 6.7 mm² |
| One flat | 115° | 42° | 15° | none | 0.7 mm | 5.8 mm | 3.2 mm² | 7.3 mm² |
| One flat | 105° | 15° | 15° | none | 0.6 mm | 2.1 mm | 2.1 mm² | 5.0 mm² |

![A column for each hinge; orange is where the ear lies against the cone](case/hinge_test_one_flat/hinges.png)
![One flat, the slot as far forward as the lid allows](case/hinge_test_one_flat/hinges_forward.png)

## Study: the middle hinge upside down

1 January 2027. The middle one of the three hinges mirrored vertically: its ears on the lid, its knuckle on the bottom. **Not built into a case and not printed.** When the lid turns away from the insertion angle, the ears cover the cones on one side in the outer hinges, and on the other side in the middle one. So there is less of a way out than with three equal ones.

![Outer and middle hinge, with slots that lean 15° backward](case/hinge_test_flats/upside_down.png)

**A plain mirror of version L does not go on.** The lid moves in one piece, and the outer hinges and the middle one then ask for directions that are 60° apart. Two ways around that:

- **A: all slots lean 15° backward,** half the insertion angle, and the middle hinge is an exact mirror of the others. Shown above.
- **B: the outer two stay as in L,** and only the slot of the middle one is turned, to 45° down and to the rear when closed.

Both go on in one movement at 30°, turn freely and stop at the same angle, in the model of a single hinge. Not worked out: the lid of the 2 × 6 case, with its 2.5 mm of air.

**Hold in mm,** per hinge on average, with the lid turned this far from the insertion angle. A and B are the same to within 0.01 mm:

| Away from 30° | Three as in L | Middle one mirrored |
|---|---|---|
| 2° | 0.22 to 0.23 | 0.22 to 0.24 |
| 5° | 0.22 to 0.25 | 0.29 to 0.32 |
| 10° | 0.32 to 0.35 | 0.48 to 0.52 |
| 20° | 0.64 to 0.67 | 0.90 to 0.97 |
| 30° back: closed | 1.1 | 1.5 |
| 30° further: 60° | 1.1 | 1.4 |

- **At 2° it adds nothing:** there the 0.3 mm of snap is all that holds. From 5° it adds a third, at 10° half.
- **A prints more easily:** the flats of the cones lean 15°, not 45°.
- **The slots show a little** from behind in A, a sliver at the edge of the hollow. In B the middle one is in plain sight.

**What it costs: strength.** Highest stress in an ear for the same pull on a lid that does not bend, as a change from L:

| | Closed, pulled up | Forced past fully open |
|---|---|---|
| A | about the same | in the middle one 40% more to twice as much; the outer two about the same |
| B | 15 to 45% more, in the middle one | about 40% more, in the outer two |

- **Why, in A:** outer hinges and middle one push each other sideways, and there is one against two. So the load on the middle one, and on its barrel, is about twice what it is now.
- **The slot's corner is close to the pull again** in A when the lid is forced too far: 9°, for all three. In L it is 40°, and in the version that broke 22°.
- **A lid that bends** shares the load better. With an equal share, A has 5 to 25% more stress than L closed, and mostly 10 to 45% more when forced past fully open.

3D finite elements of one ear, solid PETG that does not yield, a rigid cone, no friction. Only to compare. The scripts are not kept here.

## Second option: a hinge that sticks out behind

The flush hinge above is preferred. This one opens to 180° or more instead of 105°, and holds better when fully open. In return it sticks out behind the case, and its round undersides print worse. The snap and the 8 mm diameter are the same. Model: `hinge_behind.py`; nothing is printed.

Requirements:

- The axis lies 1 mm behind the case's rear wall. The opening angle is whatever follows.
- The outside of the ears is a plain cylinder: no added flats, tapers or flanges. A little weaker is fine.
- The rear walls stay straight.
- As before: the slot is hidden when closed, the flats keep their full width, and only the hold closed and fully open counts.

The current version, with a lid of 12 mm and a bottom of 24 mm (roughly the heights of the tool layout):

| | |
|---|---|
| Sticks out | 5 mm (8 mm hinge) |
| Opens | 189.5°, until the lid's rear edge meets the bottom's wall |
| Slot | 60° forward; a 0.3 mm glimpse of it shows through the gap above the ears |
| Insertion angle | 55° |
| Hold closed / open | 2.7 / 5.0 mm |

![Closed](case/hinge_test_behind/closed.png)

![Other distances of the axis](case/hinge_test_behind/axis_out.png)

- **Printing:** the round undersides of ears and knuckle are the worst overhang, not the slot or the flats ([below](#overhang)).
- **On a table** the lid's front edge touches first, at about 188° for a case 87 mm deep.

### Set by the distance of the axis

`axis_out` is the distance from the rear wall to the axis. The rest follows from it:

| axis_out | sticks out | opens | slot, forward |
|---|---|---|---|
| 0 mm (K) | 4 mm | 180° | 45° |
| 1 mm | 5 mm | 189.5° | 60° |
| 2 mm | 6 mm | 199° | 75° |

The slot angle is 45° + 15° per mm, which hides the slot equally well at 0, 1 and 2 mm. Lid of 12 mm, bottom of 24 mm.

**No stop bump under the hinge.** When the lid is forced too far, it turns on its far rear edge, about 11 mm from the axis. That is what we want: a bump just under the ears halves that distance and so doubles the pull on the hinges.

### Overhang

![Overhang of both parts as printed](case/hinge_test_behind/overhang.png)

How far a 0.2 mm layer reaches out past the one below it, at worst:

| | axis_out 0 | axis_out 1 mm |
|---|---|---|
| Underside of the ears | 1.2 mm | 2.3 mm |
| Underside of the knuckle | 0.9 mm | 1.9 mm |
| Flats of the cones | 1.3 mm | 0.5 mm |
| Slot in the ears | 45°, none | 0.3 mm |

Under ears and knuckle only the first layer is that bad; the next reaches 0.5 to 0.6 mm.

## Latch: how it attaches to the lid

### Version "slot-less" (locked)

Model in `latch.py`, output in `case/latch_slot-less/`; not printed. How it holds the case shut is left for later: the lower part is only a plain plate.

![The latch on the lid](case/latch_slot-less/latch.png)

- The hinge turned inside out. The latch lies in a recess in the lid's front, flush with it, and is as wide as the recess (40 mm).
- Fixed cones on the side walls of the recess point inward, into hollows in the ends of the latch. The slots are in the latch.
- The axis is 4.25 mm above the parting plane, so cones and hollows are entirely in the lid. Size and snap are those of the hinge.
- The outlines are circles and lines tangent to them. Latch: a circle of 8 mm, its front face, and a 45° line down to the plate; a flat along the top edge makes a corner with the front, 0.14 mm outside the circle. Recess: a circle 0.25 mm clear of that corner, the stop, and a straight back.

| | |
|---|---|
| Insertion angle | -45°: swung inward, with the lid open or loose |
| Tilt of the cones' flats | 45°, top to the rear; the most that prints without support |
| Slot in the latch | at 90° to its body; faces the back of the recess when closed, so it does not show |
| Swing | 110°, stopped by the lid above the recess; with the clearance it touches at about 114° |

**Why it stops at 110°:** at 135°, half a turn from the insertion angle, slot and flats line up again. The lid above the recess stops the latch before that, and also blocks the way out. Hold in mm:

| stop | closed | 30° | 60° to 80° | 90° | 100° | 110° | 120° | lid's front edge |
|---|---|---|---|---|---|---|---|---|
| 100° | 2.1 | 2.8 | over 4 | 4.9 | 4.2 | | | 2.6 mm |
| **110°** | 2.1 | 2.8 | over 4 | 4.9 | 4.2 | 3.6 | | 1.6 mm |
| 120° | 2.1 | 2.8 | 3.6 or more | 4.9 | 4.2 | 3.6 | 3.3 | 0.4 mm |
| none, open at the top (180°) | 2.1 | 2.8 | 2.8 | 2.1 | 1.7 | 2.5 | 3.3 | |

Tried before:

- **Outward insertion angles** (45° to 90°): the slot shows from the front.
- **Swinging 180°**: with upright flats the latch lifts out at 135° (hold 0.2 mm); 30° tilt gives 1.0 mm at the weakest point, 45° gives 1.7 mm.
- **Insertion at -30°**: closed hold drops to 1.0 mm. Beyond about -47° the latch runs into the lid behind the recess.

**Printing**, without support:

- **Lid, upside down:** the cones grow out of the side walls at 45° and their flats lean 45°. In layers of 0.2 mm nothing reaches more than 0.21 mm past the layer below, and nothing starts in the air.
- **Latch, on its front:** the flat along the top edge overhangs 60°, which is good enough there because nothing depends on its exact size. A fully round edge would start level with the bed.

Still unsure: the ends of the latch are backed by a solid bar and the cones by the lid's walls, so both give less than the hinge's ears. The same overlaps may snap harder.

### Version with flexing ears

Model in `latch_flex.py`, output in `case/latch_flex/`; not printed. For PETG. Angles and stop are those of "slot-less"; the axis is lower and the body thicker.

![Latch and lid](case/latch_flex/parts.png)
![Side profiles](case/latch_flex/positions.png)
![Going on, and the flange](case/latch_flex/working.png)

- Two slits in the front of the latch, 2.3 mm wide and 19 mm down from the axis, cut its ends loose. Each end is an ear on a leg that bends inward.
- **The slits zigzag:** below the ear they jog outward at 30°. So the ear is 6.0 mm thick, for the hollow and the dip behind it, and the leg 4.5 mm.
- **Snap:** the slots get less deep towards the hollows. That pushes each ear in by 0.8 mm, most at 1 mm from home; there it springs back. This is the only snap: the flats pass the slots with 0.45 mm of room on each side.
- **A flange on the lid** sits in each slit and keeps it from closing: a convex wedge of 45°, 2.0 mm thick, that points at the axis from the rear top corner of the recess. At -45° it lies over a dip of the same shape in the ear, so there the ear can flex. From closed on it faces solid ear, and the ear can move only 0.1 mm.
- **Why the flange matters:** cones and hollows are at 45°, so any pull on the latch also pushes the ears in.
- **Why this shape:** all that the flange covers while the latch goes on must be a dip, and a dip does not block. From there to closed the latch turns 45°, so a wedge of 45° about the axis has then just left its dip, and all of it blocks: 5.1 mm² per ear closed, 6 mm² from 15° on. A wider wedge, or a tip past the axis, adds nothing when closed. It points the way the latch goes on, so its dip needs no extra width.
- **Tried before:** a smaller wedge from the roof (4.1 mm²), and two bars across two grooves (8.3 mm²), dropped as too fiddly.
- **Strain** about 1.5% at most, and about 25 N to flex one ear.
- **The legs carry the whole pull** that keeps the case shut: 21.2 mm² each, about 7 MPa at 100 N on the case. Much of that is bending, because the legs lie in front of the axis; so a thicker body helps most.
- **Axis 3.0 mm above the lid's edge** (`axis_height`), as low as it can go without cheeks on the lid, which would widen the room the latch takes from the box. The cones reach (1.461 + √(3.046² − 1.461²)) / √2 = 2.92 mm below the axis: half the thickness between the flats, and the radius of a cone at its thick end.
- **Body 4.7 mm thick** (`plate`), as thick as passes the lid's lower rear corner while going on at -45°: 4 − 0.25 + (4.391 − axis_height) / √2. The numbers are the hinge radius, the clearance and the depth of the recess behind the axis. Thicker, and the model bevels that corner, out of the 2 mm wall to the sockets.
- **Room taken**, from the front of the box: 8.4 mm in the lid; in the bottom 7 mm at its top edge and 5 mm below that.
- **Axis lower still, with cheeks:** at 0.25 mm a full 8 mm body fits, with a notch for the lid's corner, and both halves lose about 8.3 mm. Not chosen, because of the cheeks.
- These are plain beam formulas with 2000 MPa for printed PETG; not tested.
- The plate is 23 mm long below the axis, for the legs. A thinner ear or longer slit makes it softer.

### Holding the case shut

Model in `latch_catch.py`: the latch with flexing ears, plus teeth and a catch. Output in `case/latch_catch/`: lid, latch and a piece of the bottom half. Not printed.

![Teeth and catch](case/latch_catch/catch.png)

- **Teeth carry the pull.** One on each side of the recess, 2 mm deep with faces at 45°, in a notch in the latch's side edge. The faces curve about the axis, so a pull does not swing the latch open. Tips and notches have a radius of 0.5 mm.
- **They also pull the lid down.** When closed, the undersides of the teeth overlap the notch faces that rest on them by 0.05 mm (`preload`). Over the last third of the way in, 1.6 mm, that stays the same: there the faces are concentric, so the pull does not swing the latch open. Before that it builds up over ramps of 1 in 12, at the front of the tooth and the rear of the notch, from 0.21 mm of room.
- **What the 0.05 mm does:** the cones are at 45°, so the pull first pushes the ears in, and they can give 0.12 mm before the flanges stop them. So it takes out the play with a few N, like a spring. Beyond 0.12 mm it gets much stiffer.
- **The latch's back is flat to the top,** except for the ears and a round strip of 2.5 mm beside each slit (`backing`). The flanges lean on those strips when the ears push against them.
- **A catch keeps the latch from swinging open.** A post on the box sticks through the latch, between two prongs with a ball each, that click into dimples in the post. To open, pull at the bottom edge.
- **Prongs:** 0.8 mm wide, as thick as the latch, fixed at both ends. The ends turn out by 60°, so a prong bows without being stretched. Full thickness all along: thinned from the back, they also twist.
- **Post:** a hexagon from the front; its underside slopes, 51° from upright, to print without support.
- **Ears:** the slits are 19.55 mm deep, level with the bottom of the slits along the prongs, and 2.25 mm wide, with flanges of 1.95 mm. The ears are 7.0 mm wide, not 6.0, and the legs 5.0 mm, not 4.5.
- **The slits bend back towards the middle** near their end, by 30° and as far as they jogged out: both slanted parts are 4 mm long from corner to corner. All bends have a radius of 4 mm on the middle line. Going on, the strain is 0.8% at the lowest bend and 1.5% at the slit's end. That end lies away from the notches: about 5.5 mm of material between them.
- **Width:** 50 mm, not 40. Only the plain area between prongs and ear slits is wider; strain and forces are the same.
- **Length:** 25.5 mm below the axis, with the teeth at 21.25. The middle of post, prongs and slits is at 10.75, halfway up the latch. That leaves 1.5 mm to the underside of the case, plus the bevel, for a fingernail. Tried and dropped: 5 mm longer, which needed a higher bottom half.
- **Calculated** with 3D finite elements, 2000 MPa and friction 0.3, not tested: ears 1.5% strain at the end of the slit while going on, about 16 N per ear; prongs 1.6% at the ball, 1.4% in the corners, about 5 N at the bottom edge to open. The beam formula in the checks says 25 N per ear, because it leaves out that the foot gives.
- **At 100 N on the case** the legs see about 12 MPa and the part between slit and notch about 16. The peak at the notch itself is not known: it came out at 37 to 48 MPa, but right beside the face that was held rigid, which exaggerates it.
- **To tune after printing:** `click`, how far each prong bends (0.25 mm), and `preload` (0.05 mm).

**Still to be decided: chamfers** on the edges of the latch, and of the recess and post around it. The model has none yet, apart from the bevel for a fingernail.

## Test print of hinge and latch together

Model in `hinge_latch_test.py`, output in `case/hinge_latch_test/`: bottom, lid and latch. Not printed.

![Two hinges and the latch on a small case](case/hinge_latch_test/test.png)

- A small, solid case of 66 × 40 × 43 mm with two hinges and one latch: [the 2 × 6 case](GRID_LAYOUT.md#the-case-in-3d) without its middle hinge, smaller and without room for tools.
- Hinges, latch, heights and round edges are the same as there, and follow when that case changes. The hinges are as far from the ends as its outer two, 8 mm.
- **Print** the bottom upright, the lid upside down and the latch on its front, all as they are in the files and without support. The latch in PETG.
- **Put together:** the latch on the loose lid first, swung inward by 45°. Then swing the latch out, and put the lid on the bottom, opened to 30°, with both hinges in line with their slots.
- **What it does not show:** the whole case has three hinges, so there the lid takes about half as much force again to go on, and holds better.

## Test print of the latch alone

Model in `latch_test.py`, output in `case/latch_test/`. **Printed, and it works well.** The aim was a positive lock of the balls on the post, which could not be felt on the print with hinges.

![The new latch](case/latch_test/test.png)

It is `LongLatch` in `latch_catch.py`, and [the 2 × 6 case](GRID_LAYOUT.md#the-case-in-3d) has it. The larger case is too low for it, only 24 mm under the lid, and keeps `CatchLatch`. The differences:

| | `CatchLatch` | `LongLatch` |
|---|---|---|
| Legs of the ears (`leg`) | 5.0 mm | 7.0 mm, as thick as the ears: the slits are straight |
| How far the ears snap in (`flex`) | 0.8 mm | 0.6 mm. With 2D finite elements: 22 N per ear instead of 21, strain about 1.5% |
| Length below the axis (`length`) | 25.5 mm | 29.5 mm, to where the rounding below the front of the 2 × 6 case starts. Sticks 2.5 mm out below the case that is 24 mm high under the lid |
| Scallop in the lower edge, seen from the front (`scallop`) | none | 2 mm deep, 20 mm wide |
| Lower edge, all along the scallop too (`nail`) | bevel of 1.2 mm at the rear | bevel of 2.2 mm; the 2.5 mm that is left is rounded off. A larger bevel would thin the wall between scallop and post, now 1.0 mm |
| How far each prong bends (`click`), and with it the depth of the dimples in the post | 0.25 mm | 0.4 mm |
| Teeth in their notches (`preload`) | 0.05 mm overlap | 0.2 mm of room |
| Height of the teeth, below the axis (`tooth_z`) | 21.25 mm | 12.5 mm, level with the middle of the post |
| Top of the post (`post_top`) | level | slopes by 30° like its underside, up to the parting plane |
| Front of the post (`proud`) | 0.3 mm behind the latch's face | 0.3 mm in front of it |
| Sides of the post in front of the dimples (`post_bevel`) | straight | bevelled by 30°, from 0.2 mm in front of the dimples |
| Straight part of the post and the prongs (`corner_high` to `corner_low`) | 11.2 mm | 12.7 mm, for less strain in the prongs. The top is 1 mm lower, for the slope |
| Lower ends of the ear slits (`slit_depth`) | 19.55 mm, level with the slits along the prongs | 20.55 mm, level with the lower tip of the post |

Compared before choosing. All but `short_nose` have the same post, so they fit the same bottom and lid. Calculated with 3D finite elements, 2000 MPa and friction 0.3, prongs bent by the full 0.4 mm:

| | Width (`prong`) | Ends (`prong_ends`) | Corner radius (`prong_bend`) | Squeezed at the ball | Squeezed in the corners | Stretched, at most | Pull at the lower edge to open |
|---|---|---|---|---|---|---|---|
| **`latch.stl`, chosen** | 0.8 mm | 4 mm | 1.6 mm | 2.2% | 1.9% | 1.3% | 6.4 N |
| `short_nose/` | 0.8 mm | 4 mm | 1.6 mm | 2.7% | 2.3% | 1.6% | 8.5 N |
| `options/latch_round.stl` | 0.8 mm | 4 mm | 2.4 mm | 2.3% | 1.8% | 1.4% | 6.8 N |
| `options/latch_round_long_ends.stl` | 0.8 mm | 5.5 mm | 2.4 mm | 2.1% | 1.6% | 1.3% | 6.1 N |
| `options/latch_round_wide.stl` | 1.0 mm | 4 mm | 2.4 mm | 2.7% | 2.1% | 1.6% | 11.8 N |
| `options/latch_round_long_ends_wide.stl` | 1.0 mm | 5.5 mm | 2.4 mm | 2.5% | 1.9% | 1.5% | 10.6 N |

- **The highest strain is squeezing,** in a small spot at the edge of the ball. The stretch is highest on the outer side, behind the ball: look for white marks there. Left out: where the ball touches the post.
- **Rounder corners** were left out: they relieve the corners a little, but make the prong stiffer, so the ball's edge is strained more. With 4 mm: corners 1.7%, ball 2.5%.
- **`short_nose/`** holds the version before this one, not printed either as far as known. It needs its own bottom, which is there too. The script no longer makes it.

Learned from printing the versions before this one:

- A `click` of 0.4 mm felt much nicer than 0.25.
- With balls and dimples 1 mm further back (`ball_back`) the latch locked too far from fully closed. They are back in the middle of the latch's thickness.
- No overlap at the teeth is good; 0.3 mm of room was a bit much.

How the new parts work:

- **The bevel on the post makes the latch spring open.** The balls roll over the crest right in front of the dimples and then push the latch outward. Without it they would stay on the sides of the longer post.
- **All six sides of the post now slope back by 30°** in front of the dimples. At the latch's face its corners are level with the bends in the prongs, so the gap around it stays even.
- **The notches are now in the legs,** which bend when the latch goes on. With 2D finite elements the strain in the notch is about 1.5% there. It would be worst, 1.9%, with the teeth at 20 mm, near the end of the slits.

About the test pieces:

- **The lid has not changed** since the first version of this test, so that one still fits. The ears have to stay 7 mm for that, because the lid's flanges sit in the slits. Tried in the model and dropped: slits 2.5 mm further in, which needs a new lid.
- **Two pegs** on the bottom keep the lid in place, as there is no hinge.

## Next

1. Done: [the test print](tests/test-1/README.md) with these hinges, the latch and the spring fingers in one small case. It works well.
2. Done: [test-2](tests/test-2/README.md), with 0.3 mm of snap at the flats instead of 0.2, and [test-3](tests/test-3/README.md), with cones of 88°. In test-3 the hinge turns more easily, but drags when the lid is far open. [test-5](tests/test-5/README.md) compared fourteen versions: smaller cones turn better, but all are still too stiff when far open. Why, and ideas against it: [HINGE_DRAG.md](HINGE_DRAG.md). [test-8](tests/test-8/README.md) tried three of those. **Chosen: cones of 87° with a chamfer.** All cases have it now. It is clearly lighter past 30°, and still a bit tight from closed to there.
3. Done: [test-4](tests/test-4/README.md), one closed hinge pulled straight up, in PLA. Two flats and one flat held about the same. In PETG it is still to be done.
4. Then print the whole case: three of these hinges and one latch. The 2 × 6 case from `case/grid/` ([GRID_LAYOUT.md](GRID_LAYOUT.md#the-case-in-3d)) has the printed latch and the spring fingers, but its bottom and lid will still change after that test. The larger one from `case/full/` ([README](README.md#the-whole-case)) still has the older one: test that first, with the three pieces in `case/latch_catch/`.

The commands are in the [README](README.md#hinge).
