# test-8: room for the open lid

| | |
|---|---|
| Status | printed: with room in the ears the lid turns loosely past 30°, perhaps too loosely. Towards closed all are still tight |
| Printed version | [`1109911e9697286d27198e7afbb299ec514f8fa9`](https://github.com/bartMarinissen/ratchet-case/commit/1109911e9697286d27198e7afbb299ec514f8fa9) |
| Printed | `plate.3mf`. Not noted: material, printer, slicer settings, whether the seam was moved |
| Model | `test_8.py` |

![test-8](test.png)

Four pairs of one hinge each, like those of [test-5](../test-5/README.md), with a number in front in [binary](../README.md#marking-the-parts), from 1 to 4. Read each part the way it is printed, with the hinge side up:

| Number | High dot is 1, low square is 0 |
|---|---|
| 1 | low, low, high |
| 2 | low, high, low |
| 3 | low, high, high |
| 4 | high, low, low |

**To compare them without knowing which is which, do not read on yet.**

## On trial

All have the cones of 87° of pair 3 of test-5, which was the best one there. The lid of that hinge is still too stiff towards fully open. [Why, and the ideas against it](../../HINGE_DRAG.md).

| Pair | Differs from pair 3 of test-5 | Set by |
|---|---|---|
| 1 | B: 0.15 mm of room in the ears only | `ear_room` |
| 2 | D: a chamfer on the edge of the cone that hangs lowest in the print. At the ear 1.2 mm wide and 0.3 mm deep, at the tip nothing | `edge_width`, `edge_depth` |
| 3 | A: 0.15 mm of room in the ears and on the cones | `ear_room`, `cone_room` |
| 4 | nothing: to compare with | |

Material is only taken off where the closed lid touches nothing. The snaps are the same in all four.

## How to print it

- **Print** [`plate.3mf`](plate.3mf), the way up the parts are, without support, in PLA. Every lid lies behind its bottom, with the same number.
- **Slicer:** as test-5, so the settings of test-3 without the X-Y hole and contour compensation. All pairs on one plate, so that they are printed alike.
- **Look at the cones and ears before putting the lids on.** Afterwards they may not come off by hand.

## Questions

Drag is the most from 30° to fully open, in % of the most in the hinge before test-5. From the model, for different print errors.

| Question | How to test | Expected from the model | Result |
|---|---|---|---|
| Before clicking on: is there a ridge or loose strands? | Look at the edge of the cones that faced the bed, in 4, and at the edges of the slot in the ears | Not known | Not checked |
| Which pairs turn better than 4 towards fully open? | Put each lid on once, at 30°. Turn it by its front | 4: 53 to 62. A: 0 to 2. B: 10 to 44. D: 19 to 61 | 3 (A) is the loosest, then 1 (B), then 2 (D). 4 is bad. 2 is clearly lighter than 4 |
| Is the cone's edge to blame, or the ear? | Compare D with 4, and B with 4 | Only the cone's edge: D 19. The whole face of the cone: D 41 to 47. Only the ears: D as stiff as 4, B 10 to 34 | Probably more the ears, see below |
| Do all feel the same closed? | Turn them from closed to 30° | Yes | 1 and 2 about the same, 3 stickier, 4 stiff and crunchy |
| Is there play when closed? | Close the lid, and try to shift it | No, as before | Not reported |
| How loose is the open lid, and is that a problem? | Shift it at 60° and at 90° | At 100 g A gives about 0.1 mm, B up to 0.1, D and 4 nothing | 1 feels so loose past 30° that it might have play, and 3 is looser still. 2 is preferred over 1 |
| Is there a crunch? | Turn them past 90° | Not known | In 4, near open and near closed. Not mentioned for the others |
| If one comes off: what is shiny? | Look for a narrow line and a wide band | The line is on the part that sticks out | Not reported |

## Observed

| Pair | Felt |
|---|---|
| 4, pair 3 of test-5 again | Bad. Stiff near open and near closed, and crunchy on both sides |
| 1, room in the ears | Past 30° so loose that it might have play. Tight before it |
| 3, room in both | Past 30° even looser than 1. Before 30° stickier than 1 |
| 2, chamfer on the cone | Past 30° tighter than 1. Before 30° about like 1 |

**2 is preferred over 1.** Less tightness before 30° would maybe be nice, but not at the cost of strength.

## Concluded

- **Room for the open lid works.** What was taken off is what rubbed past 30°.
- **Room in the ears alone is enough.** More room, on the cones too, only makes the lid looser.
- **It does nothing for the part from closed to 30°,** as expected: there the closed lid rests on the same surfaces as before.

## Suspected

- **The ears are more to blame than the cones.** In the model, 33 of the 36 print errors with the ears off give this order, and 16 of the 31 with only the cone off.
- **Two equal prints differ:** pair 3 of test-5 was liked best there, and the same hinge is bad here. So small differences between single pairs, such as 3 being stickier than 1 before 30°, may mean nothing.

## For the next test

Keep the chamfer of 2, and make the cones slightly smaller. From the model, with the 49 print errors that fit both test-5 and test-8. The middle case, and what 9 out of 10 stay below:

| | Pair 2, 87° | With 86.75° | With 86.5° |
|---|---|---|---|
| Drag closed, % of test-3 at its most | 20 (38) | 13 (29) | 7 (20) |
| Drag from 45° up, on average | 36 (43) | 30 (38) | 24 (33) |
| Closed lid gives at 100 g, mm | 0.00 (0.01) | 0.00 (0.03) | 0.00 (0.06) |

**Strength,** with 86.5° against pair 2:

- **The ear, which broke in [test-4](../test-4/README.md):** the same stress, pulled up closed and forced past the stop.
- **The foot of the cone:** 1% less bending strength in its weakest direction. Against test-3 that is 5%, and 10% in the direction that loses most.

**Dropped:** a second chamfer on the front edge. That edge holds the closed lid down. The ear then gets 7% more stress with a small one, and 30% with one as large as in 2.
