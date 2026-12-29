# test-5: why the hinge drags when far open

| | |
|---|---|
| Status | not printed yet |
| Printed version | |
| Printed | |
| Model | `test_5.py` |

![test-5](test.png)

Eleven pairs of one hinge each, 22 parts. All are the hinge of [test-3](../test-3/README.md), apart from one or two sizes. **What differs is in the [key](#key) at the end: compare the pairs first.** The causes under suspicion are in [HINGE_DRAG.md](../../HINGE_DRAG.md).

## How to print it

- **Print** [`plate.3mf`](plate.3mf), the way up the parts are, without support, in PLA. Every lid lies behind its bottom, with the same number of dots in its front, in rows of up to six: 8 is a row of 6 and a row of 2.
- **Slicer:** as for test-3, but without the X-Y hole and contour compensation. All pairs on one plate, so that they are printed alike.
- **Solid barrels are not needed.** Test-3 had them against breaking when the lid is forced past its stop. Do not force these.
- **Beside the hinge** the rear edges have 0.5 mm taken off, so they cannot touch.

## Questions

Put each lid on once, at 30°. Turn it by its front, with the case held the same way every time.

| Pair | Drag, 0 to 5, at 0° | 45° | 60° | 75° | 90° | Fully open | Play when closed? | Clicks on: 0 to 5 |
|---|---|---|---|---|---|---|---|---|
| 1 | | | | | | | | |
| 2 | | | | | | | | |
| 3 | | | | | | | | |
| 4 | | | | | | | | |
| 5 | | | | | | | | |
| 6 | | | | | | | | |
| 7 | | | | | | | | |
| 8 | | | | | | | | |
| 9 | | | | | | | | |
| 10 | | | | | | | | |
| 11 | | | | | | | | |

Afterwards:

- **Swap parts:** the lid of a pair that drags on the bottom of one that does not, and the other way round. That shows which half is to blame. All lids fit all bottoms.
- **Take one that drags apart** and look for a burr on the rear edge of the slot.

## Expected from the model

- Without the compensations, cones and hollows get tighter from front to back, by 0.02 mm per side each. If they are not round, that makes the unchanged hinge drag 50 to 80% more than in test-3.
- One hinge drags half as much as the two of test-3.

## Key

<details>
<summary>What differs: open this after comparing</summary>

| Pair | Differs from test-3 | Tests | Set by |
|---|---|---|---|
| 2 and 8 | nothing | how much two equal prints differ | |
| 1 | cones 0.05 mm per side less high | not round: the cone | `cone_flat` |
| 11 | cones 0.1 mm per side less high | the same, more of it | `cone_flat` |
| 5 | hollows 0.05 mm per side wider, front and rear | not round: the hollow | `hollow_wide` |
| 9 | both of 0.05 mm | not round: both | `cone_flat`, `hollow_wide` |
| 10 | cones 0.1 mm less high, only on the side that faced the bed | that side sags | `cone_under` |
| 4 | a groove at the foot of the cone, and the ear's edge rounded | a blob in the crease | `crease`, `ear_round` |
| 7 | the same, and cones 0.05 mm per side less high | likely final version | |
| 3 | cones of 87° | too tight all round | `cone_angle` |
| 6 | snap of the flats 0.2 mm, not 0.3 | damage from clicking on | `flats_overlap` |

| If this turns better than 2 and 8 | Then |
|---|---|
| 5 | the hollow is too narrow, so not round |
| 1, 10 and 11, but not 5 | the cone is too high, most likely because its underside sags |
| 4 | the crease |
| 6 | the snap |
| 3, and none of the others | too tight all round |
| none, or 2 and 8 differ as much as the rest | the cause is elsewhere, or the prints vary too much to tell |

3 can also help if the cones are not round, so on its own it says little.

</details>
