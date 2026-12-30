# test-5: why the hinge drags when far open

| | |
|---|---|
| Status | printed: compared by feel, without the key. Some comparisons are still open |
| Printed version | [`e576e7356929f79af0169f00993685e78ebf8785`](https://github.com/bartMarinissen/ratchet-case/commit/e576e7356929f79af0169f00993685e78ebf8785), the last one before printing |
| Printed | `plate.3mf`, planned with the slicer settings of test-3 but without both X-Y compensations. Material and printer not noted |
| Model | `test_5.py` |

![test-5](test.png)

Fourteen pairs of one hinge each, 28 parts. All are the hinge of [test-3](../test-3/README.md), apart from one or two sizes. **What differs is in the [key](#key) at the end: compare the pairs first.** The causes under suspicion are in [HINGE_DRAG.md](../../HINGE_DRAG.md).

## How to print it

- **Print** [`plate.3mf`](plate.3mf), the way up the parts are, without support, in PLA. Every lid lies behind its bottom, with the same number of dots in its front, in rows of up to seven: 9 is a row of 7 and a row of 2.
- **Slicer:** as for test-3, but without the X-Y hole and contour compensation. All pairs on one plate, so that they are printed alike.
- **Solid barrels are not needed.** Test-3 had them against breaking when the lid is forced past its stop. Do not force these.

## Questions

Put each lid on once, at 30°. Turn it by its front, with the case held the same way every time.

The result is in words, under [Observed](#observed), not in marks from 0 to 5.

Afterwards:

- **Swap parts:** the lid of a pair that drags on the bottom of one that does not, and the other way round. That shows which half is to blame. All lids fit all bottoms.
- **Take one that drags apart** and look for a burr on the rear edge of the slot.

## Expected from the model

- Without the compensations, cones and hollows get tighter from front to back, by 0.02 mm per side each. If they are not round, that makes the unchanged hinge drag 50 to 80% more than in test-3.
- One hinge drags half as much as the two of test-3.

## Observed

All went together, some more easily than others; which ones was not noted. Every pair turns easily around the insertion angle, 30°, and gets stiffer from there towards closed and towards open.

| Pair | Felt |
|---|---|
| 1 | A little better than before. A range that is not stiff around the insertion angle, some stiffness towards closed, a bit more towards open. That ramps up slowly and levels off around 70° |
| 2 | Stiff over the same range as 1, but stiffer |
| 3 | Same range, better than 1 |
| 4 | The stiffest up to there. Like a V: least around the insertion angle, and in proportion to the distance from it |
| 5 | Nice in the half towards closed, but ramps up high from the middle to fully open |
| 6 | Like 5, a bit stiffer everywhere. Crunchy past 90° |
| 7 | Better than 1, worse than 3, same profile |
| 8 | Like 6 but stiffer, also crunchy towards closed |
| 9 | Smooth, comparable to 3. Changes from stiff to smooth more quickly, with a slight crunch where it is stiff |
| 10 | Like 9, with a slower change and slightly more stiffness at most |
| 11 | Like 10 |
| 12 | Like 8, but stiffer when almost closed |
| 13 | Gentle changes, not very stiff, but crunchy at open and closed, and quite stiff when open. Like 4, less stiff when closed |
| 14 | A slightly less stiff version of 13 |

Asked afterwards:

- **Play:** none, in any pair.
- **Of 3, 9 and 10, 3 is preferred,** though it is not perfect: a more constant stiffness might be nicer. 10 is too stiff towards closed, and 9 crunches unpleasantly towards open.
- **3 and 8 cannot be taken apart** by hand, so their lids were not swapped.

Not noted: how firmly each clicks on.

## Concluded

This gives away the key.

- **The cones are too high.** All six lids with cones that are less high turn better than the unchanged 2 and 8: 1, 3, 7, 9, 10 and 11.
- **It is mostly the side that faced the bed.** 10 loses 0.1 mm only there, 11 loses it on both sides, and they feel the same.
- **A wider hollow alone is not enough.** 5 is nice towards closed, and still stiff when open.
- **The groove and the rounded edge of the ear do not help.** 4 has only those and is among the stiffest.
- **The snap matters less than the cones.** Within one kind less snap is a bit less stiff: 6, then 8, then 12, and 14 less than 13. But 14, with the least snap, is still quite stiff when open.
- **Equal prints differ:** 2 and 8 are the same, and only 8 is crunchy. So small differences between pairs say little.

## Suspected

- **The bed side of the cones sags by about 0.1 mm.** With the stiffness model, every good fit to these results needs 0.08 to 0.12 mm of it; without any, the best fit is much worse. The model does not explain all: it expects 1 and 5 to turn far better than they do.
- **A more constant stiffness may be possible** with blunter cones that press on the hollow near their points all the time. In the model the stiffness then varies by a factor of 1.2 to 1.6 over the whole turn, with cones of 86°, 0.1 mm less high on the bed side, and 0.11 mm tighter along the axis. For the unchanged hinge that is more than 40. Not tried in print. The ears then stay bent, which may slacken over time.
- **What crunches is not known.** It is in pairs with little and with much snap (6, 8, 9, 12, 13).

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
| 14 | snap of the flats 0.1 mm, not 0.3 | only the snap | `flats_overlap` |
| 6 | snap of the flats 0.2 mm, as in test-1 and test-4 | the same | `flats_overlap` |
| 12 | snap of the flats 0.4 mm | the same | `flats_overlap` |
| 13 | no snap of the points, was 0.1 mm. In the model this lid gives up to 0.1 mm, not 0.02 | the same, the other snap | `points_overlap` |

| If this turns better than 2 and 8 | Then |
|---|---|
| 5 | the hollow is too narrow, so not round |
| 1, 10 and 11, but not 5 | the cone is too high, most likely because its underside sags |
| 4 | the crease |
| 14 and 6, and 12 turns worse | the snap: clicking on damages something |
| 13 | the same, but at the points |
| 3, and none of the others | too tight all round |
| none, or 2 and 8 differ as much as the rest | the cause is elsewhere, or the prints vary too much to tell |

With 14, 6, 2 and 8, and 12 there are four steps of the flats' snap, 0.1 to 0.4 mm. They also show how firmly each clicks on.

3 can also help if the cones are not round, so on its own it says little.

</details>
