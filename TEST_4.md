# Test 4: how much one closed hinge holds

Pulled straight up, on one hinge with nothing else holding the lid. Model in `hinge_pull_test.py`, output in `case/hinge_test_pull/`.

**Printed in PLA and tested, 29 December 2026.** Not in PETG, which is what the case's bottom is meant to be. Printed from commit [`6c7c3573eeb609da6773dd13ec07c17071c885ec`](https://github.com/bartMarinissen/ratchet-case/commit/6c7c3573eeb609da6773dd13ec07c17071c885ec), the last one that changed the STL files. Built again from that commit, all four parts are the same solids. The test is closed: its script and files stay as they are.

| | Two flats (version L) | One flat |
|---|---|---|
| Slot, forward / lid in at / opens | 15° / 30° / 105° | 42° / 30° / 115° |
| **Held** | **19 kg** | **18 kg** |
| **Failed at** | **20.5 kg** (11 + 9.5), on a bounce | **19 kg** |
| How | one ear sheared along a layer line, right through its middle | slipped out |
| Put together again | | held 11 kg, failed at 16 |
| Model, but for solid PETG | slips out at 18 kg | slips out at 24 kg |

One pair of each. Ears and barrels were printed solid. The hinge itself carries about 8% more than the weight, because the lid leans on the bottom in front.

![How it hangs](case/hinge_test_pull/setup.png)

## Seen on the way

| Two flats | |
|---|---|
| 4 kg | start; a slight lean showed some time after |
| 9.5 kg | some widening right around the hinge, slack being taken up |
| 19 kg | holds |
| 20.5 kg | broke, on a bounce |

| One flat | |
|---|---|
| 5.5 kg | gap on one side |
| 8 kg | gap on both sides, not equal |
| 11 kg | gap on one side again |
| 18 kg | holds |
| 19 kg | slips out |

## What it says

**All of this is about PLA.** It is stiffer than PETG and usually breaks sooner when bent, so neither the weights nor the way it broke carry over. The model was only run for PETG, so its forces cannot be checked against this test.

- **Closed, the two hold about the same.** In the model, in PETG, the one flat holds a third more. With one pair of each, a difference of 1 kg says nothing.
- **They fail differently.** The one flat let go whole and went back together, but held less after that: more than 11 kg and less than 16. The two flats broke.
- **The break is where the model has the most pull across the layers:** in the ear, in front, level with the axis. There it has about 33 MPa at 18 kg, in PETG. In PLA that will be roughly the same, as it follows mostly from the force. It says nothing about how well layers of PETG hold.
- **Both hung crooked,** so one ear probably carried more than the other. The model pulls both alike. What that costs was not tested.
- **The bounce** adds an unknown force, so 20.5 kg is not the limit of the two flats at rest. That is 19 kg or more.

Not tested: the same in PETG, and opening the lid too far.
