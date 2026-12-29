# Test prints

| | On trial | Status | Printed version |
|---|---|---|---|
| [test-3](#test-3-looser-fingers-and-sharper-cones) | More room around the fingers, sharper cones in the hinges | printed in PLA: all fingers are free, but hold little | [`4658eba`](https://github.com/bartMarinissen/ratchet-case/commit/4658eba28c5cbab99d804f006efd155a8462d7a0) |
| [test-2](#test-2-pockets-without-plugs) | Pockets without plugs, a firmer hinge, a thicker rim, higher fingers | printed, first results: the fingers are stuck | [`50576e8`](https://github.com/bartMarinissen/ratchet-case/commit/50576e817758708d99c2b2554e271b1b6e812219) |
| [test-1](#test-1) | The latch, the spring fingers, the new hinge | printed, works well | [`241576c`](https://github.com/bartMarinissen/ratchet-case/commit/241576c71534f35a9a27f9e0fc42a99dfbffc9c6) |

*Printed version* is the commit with exactly what was printed: [how it is recorded](#recording-what-was-printed).

## test-3: looser fingers and sharper cones

Model in `test_3.py`, output in `case/test-3/`. **Printed** in PLA, from commit `4658eba28c5cbab99d804f006efd155a8462d7a0`: [found so far](#test-3-found-so-far). It is [test-2](#test-2-pockets-without-plugs) again, on the same latch, with two changes:

| | Was | Now | Set by |
|---|---|---|---|
| Room in front of the fingers and at their sides | 0.2 mm | 0.28 mm; still 0.5 behind | `gap` in `Finger` |
| Cones of the hinges, in hollows of 90° | 89° | 88°, so 0.07 mm of room at their wide end instead of 0.04 | `cone_angle` in `Hinge` |

![Pockets and rim](case/test-3/pockets.png)

**Print** [`plate.3mf`](case/test-3/plate.3mf), or [`plate_cylinders.3mf`](case/test-3/plate_cylinders.3mf) for barrels of solid plastic. That one has a cylinder in each barrel of the lid, exactly as large: 7.8 mm wide and 6 mm long, without the cones. Make both modifiers and give them 100% infill, as [for test-2](#test-2-pockets-without-plugs). They are inside the lid, so unlike those of test-2 they cannot fill the hinges. The latch of test-2 fits, and so does its lid or bottom, to compare.

| Question | How to test | Expected from the model | Result |
|---|---|---|---|
| Are the fingers loose? | Push each one before a socket goes in | 0.08 mm more room than in test-2. If the seam sticks out further than that, some still stick | Yes, all of them |
| Does the lid turn easily? | Open and close it, without the latch | The points still press on the bottom, but at the axis, where that hardly slows it down | Better than test-2, but not as well as test-1, from the other printer. Past 60° it [drags more](#test-3-found-so-far) |
| Is there still no play? | Close the lid and try to shift it | 0.02 mm, as before, if the points print sharp | |

The questions of test-2 that need loose fingers are open as well.

**The 2 × 6 case has this gap already,** in its scripts and in `flexure.csv`, but its files are not built again until the test is good. All pockets keep four fingers, [in slightly other places](FLEXURE.md#places). At the feet of eight pairs of them a hole joins the slots. That is not in this test.

### test-3: found so far

Printed from `plate_cylinders.3mf`, with 100% infill in the barrels.

**The slicer was set differently** than for test-2, in four ways at once:

- arc fitting on, although the printer is an X2D
- smoothing in the height (z) off
- X-Y hole compensation 0.02 mm
- X-Y contour compensation -0.02 mm

**Measured,** in mm:

| | Nominal | test-2, PLA | test-3, PLA |
|---|---|---|---|
| Pocket for 15 mm, diameter | 22.3 | 22.2 | 22.3 |
| Pockets for 6 and 4.5 mm, diameter | 12.0 | 11.8 | 11.8 and 11.84 |
| Outside of the bottom, left to right | 66.0 | 65.9 | 65.85 |
| Outside of the bottom, front to back | 42.0 | 41.95 | 41.92 |

The two compensations should make a hole 0.04 mm wider and the outside 0.04 mm smaller. The outside did that. The pockets changed by 0 to 0.1 mm, which is about what a caliper can tell.

- **All fingers are free.** Both the model and the slicer settings changed, so this does not tell which of them did it. Together they make the gap about 0.32 mm in front and at the sides, instead of 0.2.
- **They grip the sockets a lot less than those of test-2,** and do almost nothing to the 15 mm socket.
- **Suspected: in test-2 most fingers were stuck somewhere down in their slot.** Then only the part above that bends, which is stiffer. Not checked on the print, but it fits the model, for the pocket for 6 mm at 0.2 mm of push:

| Finger | Force |
|---|---|
| Free, as designed | 0.46 N |
| Free, with the two compensations: 0.04 mm thinner, and 0.02 mm less push | 0.38 N |
| Stuck up to 5.5 mm above its root | 0.74 N |
| Stuck up to 8.5 mm above its root | 1.1 N |

The old fingers could be stiffer to the touch, but that is hard to feel.

So stuck fingers can easily have pressed two or three times as hard as these. That also means that **the design itself holds a large socket too weakly.** In test-1, with free fingers, the 14 mm socket only just stayed in upside down, and the 15 mm one is heavier.

- **Upside down without the lid,** the small sockets only just stay in, and the 15 mm one drops out. That one is not even held well sideways.
- **So the print grips less than the model says,** also in the small pockets. By the model, with the compensations and the friction assumed for test-1, four fingers hold about 40 g. The small sockets weigh about 13 g, estimated from their size, so they should stay in easily. The 15 mm one is about 58 g, too heavy in any case. Why is not known.
- **Fingers 3 mm higher make no real difference:** the 4.5 mm socket is held like the 6 mm one.
- **The fingers stick out about as far as designed,** in the pocket for 15 mm: 21.5 mm between one pair of opposite fingers and 21.2 between the other, where the model has 21.4. That is rough, because they bend so easily. So the weak grip there does not come from fingers that stick out too little. The small pockets were not measured; there it should be 11.1 mm.
- **The hinge drags when the lid is far open.** The barest hint of it starts at 60°, it is at its most around 75 to 80°, and then stays the same until fully open.
- **The cause of that drag is not certain.** Suspected is the round of the cones, where it runs along the ear behind the slot. Up to about 30° a flat faces that part of the ear. In the model the round then slides under it bit by bit: over 22° of the circle with the lid at 45°, 37° at 60°, 52° at 75°, 67° at 90° and 76° fully open. So that contact starts earlier than the drag, and goes on growing after the drag has levelled off.

**For the next test:**

- Fingers that stick out twice as far, 0.9 mm instead of 0.45, which also allows for more variation in the size of sockets. And 0.2 mm thicker.
- What to do about the drag of the hinge is still open.

## test-2: pockets without plugs

Model in `test_2.py`, output in `case/test-2/`. **Printed,** from commit `50576e817758708d99c2b2554e271b1b6e812219`: [found so far](#found-so-far).

![test-2](case/test-2/test.png)

A small case of 66 × 42 × 43 mm, like test-1, with pockets for the 6, 15 and 4.5 mm sockets, from left to right. They are those of [the 2 × 6 case](GRID_LAYOUT.md#the-case-in-3d), with the same depth, width and spring fingers. This differs from that case:

| | Was | Now | Set by |
|---|---|---|---|
| Hexagonal plugs in the pockets | nominal size, half as high | none, a flat floor | `plugs` |
| Snap of the hinges' flats, both sides together | 0.2 mm | 0.3 mm | `flats_overlap` in `Hinge` |
| Where the squeeze of the flats starts, before home | 3.3 mm | 3.2 mm, 80% of the radius | `flats_travel_share`, already the default |
| The same for the points | 2.0 mm | 3.2 mm, 80% of the radius | `points_travel_share`, already the default |
| Rim of the lid at the shadow line | 0.8 mm | 0.9 mm | `rim` in `ShadowLine` |
| Gap between rim and bottom, with the ledge still 1.2 mm | 0.4 mm | 0.3 mm | |
| Fingers in the pocket for 4.5 mm | 7.7 mm below the face | 3 mm higher, and tilted outward by 2° | `raise_by` and `raise_tilt` |

To build it with other values: `uv run --all-groups test_2.py snap=... rim=...`

![Pockets and rim](case/test-2/pockets.png)

**Print** [`plate.3mf`](case/test-2/plate.3mf), in the same way as [test-1](#the-piece). The latch is the same as in that print, so an old one fits: leave it out of the plate then. Bottom and lid are both new, and do not fit the old ones, which are 2 mm less deep.

**For barrels of solid plastic** there is [`plate_cylinders.3mf`](case/test-2/plate_cylinders.3mf): the same plate, with a cylinder around each barrel of the lid, 1 mm larger than the hinge. Make both cylinders modifiers in the slicer and give them 100% infill. **Without that they print as solid parts and fill the hinges.** In OrcaSlicer they are parts of the lid. PrusaSlicer opens them as separate objects: first merge them with the lid into one object of several parts.

| Question | How to test | Expected from the model | Result |
|---|---|---|---|
| Do sockets drop in all the way, however they are turned? | Put each one in a few times, turned differently | Nothing left to line up with. The fingers grip it 5.3 mm above the floor, 8.3 in the pocket for 4.5 mm and 10.5 in that for 15 mm | |
| Do they still stand straight and firm? | Shake the case sideways, then turn it upside down without its lid | Only the fingers hold them, as before: the plugs were loose in the sockets | |
| Does the 15 mm socket stay in upside down? | The same | Not sure: the 14 mm one in test-1 only just did, and this one is larger. The lid stops it after 0.5 mm | |
| Are the higher fingers better? | Compare the 4.5 and the 6 mm socket, which are equally wide and high: wiggle their tops, take them out, turn the case upside down | Held higher up, so the top should move less | |
| Does the lid click on more firmly? | Hold it at 30° and press at the hinges | About half more force from the flats. The points press as hard as before, but from earlier on | |
| Do the ears take it? | Take the lid off and on a few times. Look for white marks at the foot of the ears and in the slots | About half more strain from the flats than before | |
| Does the rim clear the bottom everywhere? | Close the lid and look along the front and the sides | 0.3 mm all along. The hinges let the lid shift by 0.125 mm sideways at most | |

### Found so far

Printed from `plate_cylinders.3mf`, on another printer than test-1. The rest of the questions are still open.

- **The fingers are stuck,** more of them in PLA, but some in both PLA and PETG, and they do not seem to come loose. In test-1 they came loose straight off the printer, with the same gaps: 0.2 mm in front and at the sides, 0.5 mm behind. So the next version gets more room in front and at the sides. Behind them it stays 0.5 mm. In the 2 × 6 case all pockets keep four fingers up to 0.2 mm. With more, some only have room for three, if the walls between the slots stay 0.8 mm; [they do not have to](FLEXURE.md#places).
- **The hinge turns tightly,** in PLA, in PETG and with lid and bottom of different materials. So it is not a difference in shrinkage between the two. The cones have no clearance in their hollows (`cone_gap`).

- **Break test, in PETG and in PLA: it broke outside of the hinge,** along the layer lines where the 100% infill ended. In test-1, without that infill, the barrels snapped. So solid barrels are strong enough to no longer be the weakest part, and now it is where solid changes to normal infill. That was at the edge of the cylinders in `plate_cylinders.3mf`, 1 mm outside the hinge.

**Measured** on this printer, in mm. There are no measurements from the printer of test-1.

| | Nominal | PLA | PETG |
|---|---|---|---|
| Pockets for 6 and 4.5 mm, diameter | 12.0 | 11.8 | 11.85 |
| Pocket for 15 mm, diameter | 22.3 | 22.2 | 22.2 |
| Outside of the bottom, left to right | 66.0 | 65.9 | 65.75 |
| Outside of the bottom, front to back | 42.0 | 41.95 | 41.85 |

- **It shrinks,** by about 0.2% in PLA and 0.4% in PETG. That is rough: 0.05 mm of reading error changes it by 0.3%. Measure a longer print to be sure.
- **Walls are hardly too thick,** 0.01 to 0.02 mm per surface. With the shrinkage that explains the pocket of 22.3 mm. Those of 12 mm are another 0.1 mm smaller, but the flat jaws of a caliper read a small hole up to that much too small.
- **So sizes alone do not close a gap of 0.2 mm** around the fingers. Something else fills it. It is not the slicer: its preview showed the gaps open. The seam is suspected, not checked.
- **Lid and bottom have to be of the same material in the 2 × 6 case.** Its outer hinges are 219 mm apart. With 0.2% of difference each is 0.2 mm out of line, and there is 0.125 mm of room beside a knuckle. The rim would lose 0.25 mm of its gap at both ends.

The pockets were to be measured in the bottom, near the top: the slots of the fingers start 5.7 mm below the face, in the pocket for 4.5 mm already at 2.7. Those in the lid are not round.

- **The firmer snap adds little hold to the closed lid:** 1.15 mm instead of 1.12 in the model. The cone gets wider at its wide end, but only one corner of it catches, and the slot opens up a bit towards the outside.
- **Without plugs the pockets for 4 to 6 mm are all the same,** because those sockets are equally wide and high. Only the labels tell them apart.

**If it is good,** what is on trial moves to the 2 × 6 case.

## test-1

One small case that collects what is on trial, so that it all gets tested in one print. This page says what is tested and how, and keeps the results. Every new test gets a number, a row in the table and a section here.

Model in `test_1.py`, output in `case/test-1/`. **Printed, and it works well,** apart from [the plug in the pockets](#found-the-socket-has-to-line-up-with-the-plug). An empty result was not tested. Printed from commit `241576c71534f35a9a27f9e0fc42a99dfbffc9c6`, where this script is still `next_test.py` and its output is in `case/next_test/`. Running `test_1.py` now gives a slightly different hinge, because its defaults have changed since.

![test-1](case/test-1/test.png)

| | On trial | Status |
|---|---|---|
| 1 | [The new latch, on a real case with hinges](#1-the-new-latch) | works well |
| 2 | [Spring fingers that keep sockets from rattling](#2-the-spring-fingers) | work well; the plug has to help the socket line up |
| 3 | [The new hinge, made to survive being opened too far](#3-the-new-hinge) | works well, results in [HINGE.md](HINGE.md#break-test-the-slot-moved-forward) |

## The piece

- A small case of 66 × 40 × 43 mm with two hinges, one latch, pockets for two sockets, and a finger on its left and right side. It is solid otherwise. It is the one of [`hinge_latch_test.py`](HINGE.md#test-print-of-hinge-and-latch-together). It follows [the 2 × 6 case](GRID_LAYOUT.md#the-case-in-3d): when that changes, this does too.
- Only what is on trial differs from that case, and it is set in `test_1.py`.
- **Print** [`plate.3mf`](case/test-1/plate.3mf). It has all three parts, the way they print: the bottom upright, the lid upside down, the latch on its front. Together they take 66 × 134 mm on the bed. No support, and 3 walls or more: then the fingers are solid. The parts are also there as separate STL files. Bottom and latch in PETG: they have the parts that bend. The bottom with a nozzle of 0.4 mm, because the gaps around the fingers are 0.2 mm. `latch.stl` is the same as the one in `case/latch_test/`. Bottom and lid of that test do not fit here.
- **Put together:** the latch on the loose lid first, swung inward by 45°. Then swing the latch out, or it hits the bottom. Hold the lid open at 30° and press it on at the hinges, 15° forward of straight down. The sockets may be in already.

## 1. The new latch

What changed and why is in [HINGE.md](HINGE.md#test-print-of-the-latch-alone). In short: straight ear slits, a longer nose that sticks out 0.3 mm, balls that click in 0.4 mm deep, a bevel that springs the latch open, and teeth with some room in their notches. That test holds the lid with pegs. Here it is held by hinges, with the air and the shadow line between the halves, as in the real case.

| Question | How to test | Expected from the model | Result |
|---|---|---|---|
| Does it lock when fully closed? | Close it, then shake the case and pull lightly at the latch | About 6 N at the lower edge to open it | Yes |
| Does it spring open? | Pull at the scallop, slowly | By itself from 2.5 mm before the end of the click | Yes |
| Do the teeth find their notches with the lid on hinges? | Close the lid without lining it up by hand | 0.45 mm of room below the teeth where they go in, 0.2 mm when closed | Yes, every time |
| Does the lid rattle, now that the teeth do not pull it down? | Shake it closed; try to lift the lid's front | About 0.1 mm of play until the balls hold it back, 0.2 mm until the teeth stop it | There is play, but the balls on the post resist it |
| Do prongs and arms last? | Click it 50 times. Look for white marks on the outer side of the prongs, behind the balls, and on the arms at the V notches | 1.3% stretch in the prongs, about 1.5% strain in the arms | |

**If it is good,** its settings move from `latch_test.py` to the defaults in `latch_catch.py`, and the cases are rebuilt with it. The case that is 24 mm high under the lid is too low for it: the latch would stick out 2.5 mm below.

## 2. The spring fingers

In each pocket four fingers stick out of the wall and press on the outside of the socket. What they look like and why is in [FLEXURE.md](FLEXURE.md). The pockets are as deep as those of the real case for 10 and 15 mm. That last one is deeper than the others, and has its fingers tilted.

**The sockets are from another set,** so the pockets in this print, and only here, are as wide as those need:

| Socket | Outside | Height | Pocket in the bottom | Sticks out | Pocket in the lid |
|---|---|---|---|---|---|
| 10 mm | 13.8 mm, as in the real case | 20.66 mm | 13.0 mm deep | 7.7 mm | 5.7 mm deep |
| 14 mm | 19.8 mm, instead of the 21.8 of the 15 mm one | 20.66 mm | 18.2 mm deep | 2.5 mm | 0.5 mm deep |

The lid leaves 0.5 mm of room above both. There is little of the 14 mm socket to hold when you take it out, because its pocket is as deep as for a taller one.

The same finger is also on both sides of the case, where you can get at it. Both are as high as in the pockets, and stick out of the wall by 0.45 mm:

- **Left: all of the finger,** from its foot to its tip, in a recess with a flat back that is open at the top. To push it, look at its gaps, and measure. There is no floor in front of its lower part, so it is about 6% softer than one in a pocket.
- **Right: a finger in a pocket's wall.** This is the pocket for 10 mm, cut open through its middle, with its round wall and its floor, but without the peg. The 10 mm socket can go in from the side. Nothing holds it there, so do not store one in it.

At both places the ledge of the shadow line is interrupted.

![The fingers in test-1](case/test-1/fingers.png)

![The fingers on the sides](case/test-1/side.png)

| Question | How to test | Expected from the model | Result |
|---|---|---|---|
| Is the finger on the left loose, all the way down? | Push it with your finger, and look into the gaps | 0.2 mm of gap at its sides, 0.5 mm behind it. It goes back until it is flush with the wall | Yes, straight off the printer |
| Is the one on the right just as loose? | Look down into the gap between finger and floor, then push it | The same, and 0.2 mm in front of its lower part. If only this one sticks, it is that gap | Yes |
| What does it do to a socket? | Push the 10 mm socket into the open pocket from the side, until it touches the wall. Then let go, and also slide it up and down | It is pushed back out by 0.45 mm. About 1 N to hold it against the wall, and 0.3 N to slide it there | |
| Are the eight in the pockets loose too? | Before the first socket goes in: push each one outward with a small screwdriver | As the one on the right | Yes, all of them |
| How stiff is it? | Take the lid off. Lay the case on its right side on a kitchen scale and set that to zero. Push the finger on the left down where it sticks out most, just below its tip, with the end of a thin ruler, at most 17 mm wide, until the ruler touches the wall left and right of it | About 100 g, with 2000 MPa for the print. It is in proportion: 50 g would be 1000 MPa, and half the hold on the sockets | Not measured, felt about right |
| Do they still rattle sideways? | Shake the case left and right, with one socket at a time. The lid may be closed, open or off | They touch the wall from 1.1 N on, the weight of 110 g. That is about 5 times the 10 mm socket and 2.7 times the 14 mm one | No, neither of them |
| And up and down? | Turn the case upside down without its lid, a hand below it. Then close it and shake it up and down | Only friction holds them, with about 0.5 N, the weight of 50 g. That is 2.7 times the 10 mm socket, but only 1.3 times the 14 mm one. The lid stops them after 0.5 mm | Upside down with the lid open both stay in, the 14 mm one only just |
| Do the fingers last? | Each socket in and out 50 times. Then leave them in for two weeks, and see how far the fingers still stick out | 0.13% strain with a socket in, 0.29% flush with the wall | Fine after 50 times. Not left in for two weeks yet |
| How much can a finger take? At the very end: it may break | Hook something thin behind the tip of the finger on the left and pull it out of its slot, a bit further each time. Let go, and see whether it goes back | At 0.8 mm it has the 0.5% that the checks allow, an estimate. It should take that easily | |
| Are the slots clean? | Look into them from above, at the closed upper ends | Roofs that lean 60°, 4.4 mm wide, with 0.5 mm of room above the finger's tip | Yes |

### Found: the socket has to line up with the plug

The fingers grip a socket before it reaches the hexagonal plug on the pocket's floor. If its hole is not in line with the plug, it stops there, and that feels as if it is all the way in. So the plugs go: that is on trial in [test-2](#test-2-pockets-without-plugs).

It is good, so [the 2 × 6 case](GRID_LAYOUT.md#the-case-in-3d) has these fingers now. **If heavy sockets still move,** they need stiffer fingers, or something soft in the lid against moving up and down.

## 3. The new hinge

On the last hinge, opening the lid too far broke the rear corners of the slots. Now the slots lean 15° forward instead of 10° backward, the lid goes on at 30° instead of 55°, and the rear bevels are even. What that does, and what else was considered, is in [HINGE.md](HINGE.md#break-test-the-slot-moved-forward). Unlike the other two, this is already the default, in `hinge_flats.py`, so both cases have it too.

**Do the last question at the very end:** it breaks the piece.

| Question | How to test | Expected from the model | Result |
|---|---|---|---|
| Did the cones' flats print cleanly? | Look at the side of the cones that faced down, before putting the lid on | They lean 45°, as on the last one | |
| Does the lid click on? | Hold it at 30° and press at the hinges | Same snap of 0.2 mm, 5 to 10% more force than the last one. The real case has a third hinge, so half as much again | |
| Does it turn freely, and stop at 105°? | Open and close it, with the sockets in | Nothing in the way | |
| Does the closed lid hold? | With the latch swung out, pull the lid straight up at the hinges, a bit harder each time | Clearly less than the last one: an ear has to open 1.0 mm, not 2.7 | |
| Where does it break when opened too far, and is it stronger? | Force the lid past its stop, like last time | Half the stress in the slot's rear corners and 30% less at the foot of the ears, for the same force. The tip of the hollow has the most, about as much as before | |

This piece has two hinges and another lid, so it shows where it breaks, but not how much stronger one hinge is. For that, print the pair in `case/hinge_test_flats/` in the same material as the one that broke.

**If it is good,** nothing has to move. **If the closed lid lets go too easily,** a new lid alone can go to 40° insertion: hold 1.7 mm, but flats that lean 55°. **If the slots' rear corners break again,** 20° forward with 25° insertion takes some more stress off them, and holds the closed lid less, 0.7 mm.

## Also in this print

Not on trial here, but it comes along with the case, so worth a look:

- **Air and shadow line:** do the halves only touch at the pads beside the latch? They are shorter here than in the real case, because the piece is only 66 mm long.

## Adding a test

1. Start a `test_4.py` like `test_3.py`, with its output in `case/test-4/`: printed tests stay as they were. Give the piece more `length` or `depth` if it needs room.
2. Add checks for it in `main`, and a line to the list at the top of the script.
3. Add a row to the table above, and a section with questions, how to test them and what the model expects.
4. Leave its *Printed version* open until the results are in.

## Recording what was printed

The model goes on changing after a print, so the results only mean something together with the version they are about. That is why every test gets the hash of the commit it was printed from: one commit with the full version, so the scripts, all their settings, and the files in `case/test-N/` that those scripts made.

**Only when the results are in,** not when the files are ready or the print has started. Until then the test can still change, and a hash would point to something that was never printed.

1. **Before printing,** commit and push the scripts together with the files they made, with all checks passing. Print from those files.
2. **When the results are in,** find the commit that was printed. Normally it is the last one that changed the print files, scripts or settings before printing: `git log -- case/test-N/`. If files were rebuilt in between, or it is not clear which ones were printed, ask; do not guess.
3. **Check that it is the full version.** Check that commit out in a separate folder (`git worktree add --detach <folder> <hash>`), run the test's script there, and compare the STL files with those that were printed. The shapes have to be the same, not the bytes: flat faces can be divided into other triangles on another computer. So where a file differs, subtract the two solids from each other, both ways: nothing may be left. For test-1 this was done: lid and latch are identical, and the bottom is the same solid.
4. **Record the full hash** in the test's section, and the short one with a link in the table at the top, in the same commit as the results. That is always a later commit than the one it names.
5. **From then on the test is closed.** Its script, settings and files in `case/test-N/` stay as they are, except for renaming. What comes next is a new test.

The commit has to stay in the history of `main`, or the hash leads nowhere. So merge a branch with a printed test as it is, without squashing or rebasing.
