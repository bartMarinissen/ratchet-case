# Hinge: why it drags when far open, and ideas against it

**Chosen, after [test-8](tests/test-8/README.md): D, cones of 87° with a chamfer** on the edge that hangs lowest in the print. That goes into the first case that is printed whole. It turns clearly lighter past 30° than the same cones without it. From closed to 30° it is still a bit tight.

## Further ideas

For after that case. None has been printed. Calculated with the 49 print errors that fit both test-5 and test-8: the middle case, and in brackets what 9 out of 10 stay below. Drag is in % of the most in test-3.

| | Drag closed | Drag from 45° up, on average | Closed lid gives at 100 g, mm | Open lid gives at 100 g, mm |
|---|---|---|---|---|
| **D, chosen** | 20 (38) | 36 (43) | 0.00 (0.01) | 0.00 |
| D with cones of 86.75° | 13 (29) | 30 (38) | 0.00 (0.03) | 0.00 |
| D with cones of 86.5° | 7 (20) | 24 (33) | 0.00 (0.06) | 0.00 |
| D with 0.05 mm of room in the ears | 20 (38) | 12 (23) | 0.00 (0.01) | 0.00 (0.01) |
| Both: 86.5°, and 0.05 mm in the ears | 7 (20) | 5 (15) | 0.00 (0.06) | 0.00 (0.06) |

- **Too tight before 30°:** smaller cones, `cone_angle` 86.75 or 86.5. The ear, the part that broke in [test-4](tests/test-4/README.md), gets no more stress. The foot of the cone loses 1%. Not below 86.5: at 86° the closed lid may give 0.11 mm.
- **Too tight past 30°:** 0.05 mm of room in the ears, `ear_room`. With 0.15 mm the lid was too loose in test-8. In layers of 0.2 mm it is not sure that 0.05 mm comes out.
- **Too much difference between equal prints:** the hinge of pair 3 of test-5 was the best one there, and bad in test-8. Painting the seam off the ends of the barrel, and thinner layers at the height of the hinge, may help. Those are guesses.
- **Still stiff on some hinges:** a drop of silicone or PTFE grease. Also a guess.
- **Dropped: a second chamfer,** on the front edge of the cone. It helps before 30°, but that edge holds the closed lid down. The ear gets 7% more stress with a small one, and 30% with one as large as the first.

## What was known before test-8

30 December 2026, after [test-5](tests/test-5/README.md), and before any of these ideas was printed.

- **Cause:** the cone rubs under the two lips of the ear, beside the slot. Around 30° it hardly touches them.
- **Best idea, A:** take 0.15 mm off the cone and off the ear, only where they touch with the lid open and not with it closed. In the model almost no drag is left from 30° to fully open. The closed lid stays as in pair 3.
- **What it costs:** the open lid gets a little loose, by about 0.1 mm, much like pair 3 at 30°.
- **To do first:** [feel for that in pair 3](#a-check-on-pair-3). It shows whether the cause is right, and whether you would mind.

## What rubs

![What rubs](case/hinge_drag/rubs.png)

The cone has two flats, so it touches the ear with two round sides. The lower one always rests in the ear. The upper one makes the difference:

- **Fact, from the drawing:** at 30° the upper side lies in the open slot. Towards closed it turns under the front lip, towards open under the rear lip. The further from 30°, the more of it touches. That is the V you felt.
- **Fact:** the pairs felt as good as the room they had there. 5 has more of it at the front lip than at the rear one: nice towards closed, stiff when open. 10 and 11 have almost none at the front lip: stiff towards closed. 3 has the same everywhere.
- **Model:** it takes little. If cone and ear together print 0.03 mm too thick on average under the rear lip, and 0.1 mm at the worst spots, that gives what was felt in the seven pairs with different cones or hollows: 1, 2, 3, 5, 9, 10 and 11. Many different shapes do that, so it does not say which spot sticks out.
- **Not explained:** why less snap felt a bit lighter, in 6 and 14. The model expects no difference.
- **Guess:** the crunch past 90° is an edge of the cone that goes under the rear lip. At the wide end that happens at 92°.

**The seam?** Sliced, one end of the barrel gets seam dots on its rim, facing the ear. There is about 0.1 mm of room for them.

- **They do not explain the V:** that room is the same from closed to 90°. If they rubbed hard, 30° would be stiff too, and there the lid turns almost freely.
- **They may add a little,** or a crunch, if a blob is higher than 0.1 mm. That can be avoided by painting the seam off the ends of the barrel.
- **The dots in the crease along the flat** have 0.3 mm of room or more, except where that crease ends at the edge of the ear: there it can be 0.07.

## Ideas

**What only touches when the lid is open can be taken off without the closed lid noticing.** That is the upper side of the cone where it lies in the slot, and the ear where it looks at the flat of the closed cone.

![Room for the open lid](case/hinge_drag/room.png)

- **A. Room in both,** with the cones of pair 3. The lightest.
- **B. Room in the ear only.** The drag goes up a little towards fully open, but the lid stays firmer.
- **C. Only smaller cones, 86°.** The simplest. But the closed lid may get some play.

![Calculated drag](case/hinge_drag/feel.png)

All from the model. The middle one of 40 cases, and in brackets what 9 out of 10 stay below:

| | Pairs 2 and 8 | Pair 3 | **A, 0.15 mm** | A, 0.10 mm | B, 0.15 mm | C, 86° | A with 86.5° |
|---|---|---|---|---|---|---|---|
| Drag closed, % | 75 (88) | 32 (48) | 32 (48) | 32 (48) | 32 (48) | 11 (24) | 18 (35) |
| Drag at 60°, % | 82 (97) | 48 (62) | 0 (1) | 1 (6) | 13 (24) | 24 (38) | 0 (1) |
| Most drag from 30° up, % | 100 | 60 (66) | **1 (4)** | 4 (12) | 33 (57) | 34 (42) | 0 (2) |
| Closed lid gives at 1 N, mm | 0.00 | 0.00 (0.01) | 0.00 (0.01) | 0.00 (0.01) | 0.00 (0.01) | 0.01 (0.08) | 0.00 (0.04) |
| Lid at 60 to 90° gives at 1 N, mm | 0.00 | 0.00 (0.01) | 0.12 (0.18) | 0.05 (0.14) | 0.03 (0.11) | 0.00 (0.01) | 0.14 (0.19) |

1 N is the weight of 100 g, here for each hinge. The right stiffness, as you put it, is between 2 (pair 3 at 30°) and 32 (pair 3 closed).

**My advice:** A. If you mind that the open lid is loose: B, or C at the risk of some play when closed. For a next plate: 3 again, A with 0.10 and with 0.15 mm, B and C.

### What else changes with A and B

- **Hold:** the jaws have to open 1.00 mm to let the closed lid out, instead of 1.14. Fully open it stays 3.54 mm. The snaps stay the same.
- **Strength:** the ear gets no more stress in A when the closed lid is pulled up, or the open one is forced past its stop. In B it gets 7% more in that second case. The cone's foot, where the barrels of test-1 broke, stays whole and carries no more.
- **The rear lip** gets thinner: 0.82 mm at its thinnest instead of 1.03.
- **Printing:** the flats stay at 45°, without support. The cone gets ledges of 0.15 mm. Sliced in layers of 0.2 mm, the room does come out: 0.16 to 0.2 mm from 60° up, and 0.05 to 0.07 near the point. In pair 3 that is 0 to 0.04 mm.
- **Settings of `Hinge`:** `cone_angle=87 ear_room=0.15 cone_room=0.15`. The last two are new, and 0 by default. The latch has its own cones and does not change.
- **Two checks need a new limit,** because of the 87° and not of the room. Pair 3 had the same: the snap of the flats lets go in the last 0.30 mm (limit 0.25), and the cones lean 46.5° (limit 46).

## Or does only the corner droop?

Your theory: not the whole upper side of the cone is too high, but only its lowest edge in the print, between the round side and the rear flat. Against that: a chamfer there, deeper at the barrel than at the tip.

![A chamfer on the corner](case/hinge_drag/chamfer.png)

- **Fact, from the drawing:** with the lid closed that edge lies in the open slot. From about 26° it goes under the rear lip.
- **Model:** together with a cone that is 0.03 to 0.05 mm too big all round, it fits the seven pairs about as well as the whole face does. Corner and whole face together fit as well too, so the feel cannot tell them apart.
- **Only the corner is not enough.** Then the closed lid would have no drag at all. And pair 3 would get lighter again towards fully open, which was not felt.
- **Damage from clicking on:** the two upper edges are the widest part of the cone, so they are squeezed most. On its own that fits badly: 14, with a third of the snap, would then turn freely. Next to the corner it does not improve the fit, but a little of it is possible. That 12 is stiffer when almost closed fits with it.

**D. Pair 3 with a chamfer** of 1.2 mm wide and 0.3 mm deep at the barrel, running out to nothing at the tip. It only helps if the cone is what is off. Most drag from 30° up, in %, middle case and 9 out of 10:

| If this is off | Pair 3 | With the chamfer | A, 0.15 mm |
|---|---|---|---|
| Only the corner, and size | 62 (65) | 19 (22) | 2 (9) |
| Corner and whole face | 55 (63) | 40 (42) | 1 (1) |
| Only the whole face | 60 (67) | 47 (61) | 1 (5) |
| Only the ears, see below | 61 (65) | 61 (65) | 0 (2) |

- **Good:** no play, closed or open (0.01 mm at 1 N). Closed it feels like pair 3. The snaps stay the same, and the ear gets no more stress.
- **Price:** the foot of the cone loses 5% bending strength at most. The chamfer leans almost 50° in the print, where the cone has 46.5.
- **Weaker at the tip is needed:** equally deep everywhere, it takes the tip off too. Then the points lose their snap, and the lid gets up to 0.2 mm of play.
- **Settings of `Hinge`:** `cone_angle=87 edge_width=1.2 edge_depth=0.3`, the last two 0 by default. Sliced in layers of 0.2 mm, the chamfer comes out as one layer: 0.2 mm deep up to 1.5 mm from the barrel, and less from there on.

**To see on a print:** take a lid that comes off. The edge that faced the bed and the one opposite, turned by half a turn, should look alike. If the corner droops, that edge has a ridge or loose strands, most at the barrel: 0.15 to 0.35 mm in the model.

## Or is it the ears?

- **Model:** errors in the ears alone fit the seven pairs just as well, with a perfect cone. The ceiling of the hollow is then about 0.13 mm too low, and another 0.1 mm at the two edges of the slot.
- **The chamfer then does nothing:** 61 stays 61. B, room in the ear, gives 34 (38), or 10 (29) if the cone is also a bit too big. A gives 0 (2).
- **Test-5 did not test this.** 5 made the hollow wider only at the front and rear, and 4 and 7 only rounded the edge at the ear's face. No pair raised the ceiling or the edges of the slot.
- **Guess:** the cone is more likely to droop. Its lowest edge starts in mid-air and overhangs 46.5°. The ceiling beside the slot overhangs 20 to 40°, and only 45° right at the top, where the slot is. But the lips end at the slot, and there the nozzle starts, stops or turns in every layer. That can leave a ridge.
- **Not calculated:** ears that stand slightly tilted, or lips that stay bent after clicking on. Ears that stand too close together act like a cone that is too big. Ear faces rubbing on the barrel would drag the same at every angle, and that was not felt.

**To see on a print:** what rubs is shiny. What sticks out has a shiny spot or line, and what it rubs against a wide shiny band. So a line on the cone's edge and a band under the rear lip means the cone. A line beside the slot and a band on the cone means the ear.

## A check on pair 3

Hold the bottom, and pull the lid straight up at the hinge, with about 300 g. Do that at 30°, at 60° and closed.

- **The model expects** about 0.1 mm of play at 30°, and none at 60° or closed.
- **If so,** the cause is right. With A the lid then feels like that from 30° to fully open, and just as loose.
- **If there is none at 30° either,** something else still clamps the cone there. Then A may help less.

## Without a new shape

| | What it could do | How sure |
|---|---|---|
| A drop of silicone or PTFE grease on the cones | Drag follows friction: with 0.1 instead of 0.3, two thirds less at every angle | Guess. Quick to try: grease 2, and compare it with 8, which is the same |
| Thinner layers, only at the height of the hinge | If the print gets 40% more exact: old hinge 35% drag instead of 100, pair 3 only 9. But then the closed lid of pair 3 may give 0.05 mm (0.11) | A guess how much thinner layers help |
| Less snap of the flats, 0.2 or 0.1 mm | A little lighter | Felt in 6 and 14, but small. It holds less |

## Looked at, and dropped

- **Room on the cone only:** the drag comes back, 39% (50) at most. And forced past its stop, the ear gets 27% more stress across the layers.
- **Cones of 85°:** the closed lid gets loose: 0.07 mm at 1 N (0.18).
- **Room on the whole upper side of the cone,** also at the front lip: the closed lid gets loose, 0.02 to 0.06 mm at 1 N (0.17).
- **Even drag, with narrow strips that keep touching:** they may be 0.3 mm wide at most, and the slicer leaves those out.
- **Even drag, by pressing smaller cones in tighter:** 0.01 mm more adds 20% drag. No print is that exact. Really even drag needs a spring.

## Suspects from before test-5

With drawings in [the earlier version](https://github.com/bartMarinissen/ratchet-case/blob/c040fd991c2efa6b3425fcfd5533bfe6cb003ed0/HINGE_DRAG.md).

| Suspect | Now |
|---|---|
| The rear edges of lid and bottom | Ruled out: on the print they are visibly clear |
| The crease between cone and barrel | Ruled out: pair 4, with a groove there, is among the stiffest |
| Damage from clicking on | Not the main cause: 14, with a third of the snap, is still stiff when open |
| The side of the cone that faced the bed sags | Partly right: that is the side that rubs. How it is off is not known |
| Cones or hollows that are not round | Possible, but many other shapes fit as well |

## How sure this is

- **The model:** the ear in solid PLA (2800 MPa) by finite elements, a rigid cone, friction 0.3. One version lets the plastic give way at 60 MPa, one does not. In both, A is far ahead; B and C trade places. The 40 cases are 20 from each, chosen to differ as much as possible.
- **Read the drag as a comparison,** not as a force.
- **If the print is half as much further off** as the model assumes, A has 26% drag and pair 3 has 146.
- **Not in it:** wear, layers, and hinges that are not quite in line.
- The scripts of the model are not kept here.
