# test-8: room for the open lid

| | |
|---|---|
| Status | not printed yet |
| Printed version | |
| Printed | |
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
| Before clicking on: is there a ridge or loose strands? | Look at the edge of the cones that faced the bed, in 4, and at the edges of the slot in the ears | Not known | |
| Which pairs turn better than 4 towards fully open? | Put each lid on once, at 30°. Turn it by its front | 4: 53 to 62. A: 0 to 2. B: 10 to 44. D: 19 to 61 | |
| Is the cone's edge to blame, or the ear? | Compare D with 4, and B with 4 | Only the cone's edge: D 19. The whole face of the cone: D 41 to 47. Only the ears: D as stiff as 4, B 10 to 34 | |
| Do all feel the same closed? | Turn them from closed to 30° | Yes | |
| Is there play when closed? | Close the lid, and try to shift it | No, as before | |
| How loose is the open lid, and is that a problem? | Shift it at 60° and at 90° | At 100 g A gives about 0.1 mm, B up to 0.1, D and 4 nothing | |
| Is there a crunch? | Turn them past 90° | Not known | |
| If one comes off: what is shiny? | Look for a narrow line and a wide band | The line is on the part that sticks out | |
