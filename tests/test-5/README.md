# test-5: why the hinge drags when far open

| | |
|---|---|
| Status | printed: every pair turns easily around 30°, and gets stiffer towards closed and towards open. Smaller cones are better, but all are still too stiff when far open |
| Printed version | [`e576e7356929f79af0169f00993685e78ebf8785`](https://github.com/bartMarinissen/ratchet-case/commit/e576e7356929f79af0169f00993685e78ebf8785) |
| Printed | `plate.3mf`. Planned: in PLA, with the slicer settings of test-3, but both X-Y compensations off. Not noted: material, printer |
| Model | `test_5.py` |

![test-5](test.png)

Fourteen pairs of one hinge each, 28 small parts, with one to fourteen dots in front. They were compared by feel, without knowing what differs.

## On trial

All pairs have the hinge of [test-3](../test-3/README.md), except for this:

| Pair | Differs from test-3 | To find out | Set by |
|---|---|---|---|
| 2 and 8 | nothing | how much two equal prints differ | |
| 1 | cones 0.05 mm per side less high | whether the cones print too high | `cone_flat` |
| 11 | cones 0.1 mm per side less high | the same, more of it | `cone_flat` |
| 10 | cones 0.1 mm less high, only on the side that faced the bed | whether that side sags | `cone_under` |
| 5 | hollows 0.05 mm per side wider, front and rear | whether the hollows print too narrow | `hollow_wide` |
| 9 | 1 and 5 together | both | `cone_flat`, `hollow_wide` |
| 3 | cones of 87° instead of 88° | whether it is too tight all round | `cone_angle` |
| 4 | a groove at the foot of the cone, and the ear's edge rounded | whether something rubs in that crease | `crease`, `ear_round` |
| 7 | 1 and 4 together | both | |
| 14 | snap of the flats 0.1 mm instead of 0.3 | whether clicking on damages something | `flats_overlap` |
| 6 | snap of the flats 0.2 mm, as in test-1 and test-4 | the same | `flats_overlap` |
| 12 | snap of the flats 0.4 mm | the same | `flats_overlap` |
| 13 | no snap of the points instead of 0.1 mm | the same, at the points | `points_overlap` |

Why these: [the suspects from before this print](../../HINGE_DRAG.md#suspects-from-before-test-5).

## How to print it

- **Print** [`plate.3mf`](plate.3mf), the way up the parts are, without support, in PLA. Every lid lies behind its bottom, with the same number of dots in its front, in rows of up to seven: 9 is a row of 7 and a row of 2.
- **Slicer:** as for test-3, but without the X-Y hole and contour compensation. All pairs on one plate, so that they are printed alike.
- **Solid barrels are not needed.** Test-3 had them against breaking when the lid is forced past its stop. Do not force these.

## Questions

| Question | How to test | Expected from the model | Result |
|---|---|---|---|
| Which pairs turn better than 2 and 8? | Put each lid on once, at 30°. Turn it by its front, with the case held the same way every time | Those with smaller cones, if cones and hollows do not print round: at least 70% less drag when far open | 1, 3, 7, 9, 10 and 11. But they are still stiff when far open |
| Is there play when closed? | Close the lid, and try to shift it | 0.02 mm; 0.1 mm for 13 | No, in none of them |
| Which half is to blame? | Swap the lids of a good and a bad pair | The drag goes with the lid | Not possible: 3 and 8 cannot be taken apart by hand |
| Does clicking on leave a burr? | Take one that drags apart, and look at the rear edge of the slot | Not known | Not reported |
| How firmly does each click on? | Hold it at 30° and press | More snap, more force | Some went on more easily than others. Which ones was not noted |

## Observed

| Pair | Felt |
|---|---|
| 1 | A little better than the hinge before. Not stiff in a range around 30°, some stiffness towards closed, a bit more towards open. That ramps up slowly, and levels off around 70° |
| 2 | Stiff over the same range as 1, but stiffer |
| 3 | The same range, better than 1 |
| 4 | The stiffest of the first four. Like a V: least around 30°, and in proportion to the distance from it |
| 5 | Nice in the half towards closed, but it ramps up high from the middle to fully open |
| 6 | Like 5, a bit stiffer everywhere. Crunchy past 90° |
| 7 | Better than 1, worse than 3, in the same way |
| 8 | Like 6 but stiffer, and also crunchy towards closed |
| 9 | Smooth, comparable to 3. Goes from stiff to smooth more quickly, with a slight crunch where it is stiff |
| 10 | Like 9, but it changes more slowly, and is slightly stiffer at its most |
| 11 | Like 10 |
| 12 | Like 8, but stiffer when almost closed |
| 13 | Gentle changes, not very stiff. But crunchy at open and closed, and quite stiff when open. Like 4, less stiff when closed |
| 14 | A slightly less stiff version of 13 |

What is liked, and what is wanted:

- **3 is the best one,** but not perfect. 10 is too stiff towards closed. 9 has an unpleasant crunch towards open. 7 is too stiff towards fully open.
- **The stiffness towards fully open is what bothers most,** as it did in test-3. In 3 it is still too much.
- **The right stiffness** is between that of 3 around 30° and that of 3 when closed. A more constant one might be nicer.
- **Towards closed some stiffness is fine.** The weight of the lid helps to close it there, and the weight of the box helps to open it.
- **Whether the lid stays open** or falls open does not matter.

## Concluded

- **The cones are too high.** All six lids with smaller cones turn better than 2 and 8, also when they are only less high: 1, 10 and 11.
- **It is mostly the side that faced the bed.** 10 loses 0.1 mm only there, 11 loses it on both sides, and they feel the same.
- **A wider hollow alone is not enough.** 5 is nice towards closed, and still stiff when open.
- **The groove and the rounded edge of the ear do not help.** 4 has only those, and is among the stiffest. So the 2 × 6 case does not get them.
- **The snap matters less than the cones.** With less snap a hinge is a bit less stiff: 6, then 8, then 12, and 14 less than 13. But 14, with the least snap, is still quite stiff when open.
- **Equal prints differ:** 2 and 8 are the same, and only 8 is crunchy. So small differences between pairs say little.

## Suspected

- **The upper side of the cone rubs under the two lips of the ear, beside the slot.** Around 30° it lies in the open slot, and both ways from there it turns under a lip. A model with that fits the seven pairs with other cones or hollows (1, 2, 3, 5, 9, 10 and 11). See [the cause, and ideas against it](../../HINGE_DRAG.md).
- **How the prints are off is not known.** This said before that the cones sag by 0.08 to 0.12 mm. But many other shapes fit as well.
- **What crunches is not known.** It is in pairs with little and with much snap: 6, 8, 9, 12 and 13.

## For the next test

- **Less stiffness from 30° to fully open:** no more than 3 has when closed. Towards closed it may stay as in 3.
- **No play when closed,** as now.
