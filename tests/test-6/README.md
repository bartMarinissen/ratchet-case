# test-6: a small case for sockets and the adapter, with the new fingers

| | |
|---|---|
| Status | printed: every finger is free, and everything is held firmly. But pushing a socket in does not feel nice |
| Printed version | [`d72377ac7cd9e3e01f549992eace46df13e61cbf`](https://github.com/bartMarinissen/ratchet-case/commit/d72377ac7cd9e3e01f549992eace46df13e61cbf) |
| Printed | in PLA, on an X2D, with the slicer settings of [test-3](../test-3/README.md) but without X-Y compensations |
| Model | `test_6.py` |

![test-6](test.png)

A small case of 88 × 68 × 43 mm with 13 pockets and 52 fingers. Hinges, latch, rim and heights are those of [the 2 × 6 case](../../GRID_LAYOUT.md#the-case-in-3d), with two hinges instead of three. No labels.

![The bottom](pockets.png)

The layout is a table in `test_6.py`: where each pocket is, and the angles of its fingers. Nothing in it is calculated, and it does not change with the case.

- **The pockets for 4 to 8 mm and the three 12-points** are as far from each other, and from the right side, as in the 2 × 6 case, with their fingers at the same angles.
- **The pocket for 15 mm** has the same fingers as in the case, but stands on its own, at the left behind the adapter.
- **The pocket for the adapter,** at the left in front. It stands on its end, stud down, as in the case. There it has no fingers yet; here it has four of 5.5 mm wide, like a socket of its size. They press on its body, 7 mm below the face.

## On trial

[The fingers](../../FLEXURE.md) are new since test-3:

| | test-3 | Now | Set by |
|---|---|---|---|
| Sticks out of the pocket's wall | 0.45 mm | 0.9 mm | `spline` in `Finger` |
| So a stored socket pushes it | 0.2 mm | 0.65 mm | |
| Entry | a round tip | a straight ramp of 30° | `spline` |
| Width | 4 mm | 3.5 mm in the smallest pockets, 8 mm in that for 15 mm | `finger_min`, `finger_max` |
| Room beside it | 0.28 mm | 0.35 mm | `side` in `Finger` |
| Slot | follows the finger | flat walls, more room in front and behind | |
| Tip | free | meets the slot's back at 0.8 mm of push, and is a lever from there on | `stop` in `Finger` |
| Pocket for 4.5 mm | fingers 3 mm higher | as the others | |

**Not in this print:** slots that are joined. In the case those are only between the pockets for 9, 10 and 11 mm, and for 14 and 15 mm.

## How to print it

[`plate.3mf`](plate.3mf) has all three parts, 88 × 190 mm together. They are also separate: [bottom](bottom.stl), [lid](lid.stl) and [latch](latch.stl). Print them the way up they are in the files, without supports, with a 0.4 mm nozzle and 3 walls or more. With the material, printer and slicer settings of [test-3](../test-3/README.md) it compares best to that one. There the barrels of the lid had 100% infill.

## Questions

| Question | How to test | Expected from the model | Result |
|---|---|---|---|
| Are the fingers loose, all the way down? | Before a socket goes in: push each one with a small screwdriver, and look into its slot | At least 0.28 mm of room in front, 0.35 beside and 0.57 behind | Yes, all of them |
| Do they stick out as designed? | Measure between opposite fingers | 10.2 mm in the pockets for 4 to 6 mm, 20.5 in that for 15 mm. 12-points: 10.3, 12.5 and 14.5 mm. Adapter: 14.7 mm | |
| Do sockets go in easily? | Put each one in a few times, also a bit askew | They land on the ramps, not on the tips | They go in, but it is uncomfortable, see below |
| And do they come out easily? | Pull them out with two fingers | About three times the grip of test-3 in the small ones, more in the 15 mm one | |
| Are they held sideways? | Wiggle and shake each one | No play | Yes, firmly |
| Is the last bit much stiffer? | Push a socket sideways until it touches the wall | Yes, about 55 times, from 0.15 mm further than stored | |
| Do they stay in upside down? | Without the lid: turn it over, a hand below it, then shake it | All of them, the 15 mm one too | |
| Does the lid go on and close with everything in? | Put it on the hinges, close it, latch it | Yes, nothing touches | Yes |
| Does anything rattle when it is closed? | Shake it | Nothing sideways. Up and down there is at least 0.25 mm of room | No, not up and down either |
| Do the 12-points hold as well as the others? | Compare 1/4 12-point to 6 mm, then the larger ones | 1/4 the same; the larger ones a bit firmer, with wider fingers | |
| Do the fingers hold the adapter? | Put it in stud down, wiggle it, turn it over | Held like the 3/8 12-point. The model takes its body for a plain cylinder of 16 mm: note it if a groove or an edge is where the fingers press | Barely, see below |
| Does the 8 mm pocket feel like the others? | Compare it to 7 mm: its pairs of fingers are 80° apart instead of 90° | Hardly any difference | |
| Do the fingers last? | Each socket in and out 50 times. Look for white marks | 0.42 % strain stored, 0.84 % flush with the wall | |
| How much grip is lost over time? | Measure between opposite fingers, leave the sockets in for two weeks, and measure again | Not known: it creeps, and that is fine as long as they still hold | |

## Observed

- Things work as expected, and everything is held firmly.
- **Pushing a socket in is uncomfortable.** The resistance builds up to a point where it just vanishes. Most noticeable with the 15 mm socket, which goes in further.
- A few fingers may be a little looser than others. Not worth fixing.
- **The adapter sits low, and the fingers barely grip it.** Its shape is more complex than the cylinder with a stud in the model.
- The lower edge of the sockets is not round. A curve goes smoothly from the end face to 45° at the outside, and stops there with a sharp corner. It is 0.1 mm wide, and 0.2 mm on the 15 mm socket.

## Concluded

- **The grip is right:** 0.9 mm out of the wall, two opposed pairs, and 3.5 to 8 mm wide.
- **The straight ramp is what feels bad.** On it a socket bends the fingers and rubs, after it it only rubs. With a straight ramp the bending takes the most force right at its end, so there the resistance falls away at once. As a simple spring, with friction of 0.25 (assumed) and that sharp corner, the 15 mm socket takes 7.2 N at most and then 3.0 N, within less than a millimetre. The 4 mm one takes 3.3 N and then 1.4 N.

## Suspected

- The adapter stands on its stud instead of on its shoulder: the hole for the stud is only 0.25 mm deeper than the stud in the model. By design its top is 1.75 mm lower than that of the sockets.
- The 15 mm socket is the worst because its force is about twice as high, and because it slides on for 10 mm after that, against 5 mm for the small ones.

## For the next test

- Another shape for the top of the finger, so that the resistance does not drop away.
- Measure the adapter, and stand it as high as the sockets.
