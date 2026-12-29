# test-4: how much one closed hinge holds

| | |
|---|---|
| Status | printed: closed, two flats and one flat hold about the same in PLA. Not done in PETG |
| Printed version | [`6c7c3573eeb609da6773dd13ec07c17071c885ec`](https://github.com/bartMarinissen/ratchet-case/commit/6c7c3573eeb609da6773dd13ec07c17071c885ec), where the script is still `hinge_pull_test.py` and the files are in `case/hinge_test_pull/` |
| Printed | the four STL files, one pair of each hinge, in PLA, on an X2D. Ears and barrels solid in both; infill of the rest not noted |
| Model | `test_4.py` |

![How it hangs](setup.png)

One hinge between two small blocks, 19 × 22 × 26 mm each, with a hole in both for a cord. Nothing else holds the lid. The pull runs 1 mm behind the hinge's axis, so the weight keeps the lid shut. The lid leans on the bottom in front, so the hinge carries about 8% more than the weight.

## On trial

| | Two flats | One flat |
|---|---|---|
| Files | [bottom](existing_bottom.stl), [lid](existing_lid.stl) | [bottom](one_flat_bottom.stl), [lid](one_flat_lid.stl) |
| Hinge | version L, as in test-1 | [the study](../../HINGE.md#study-one-flat-on-each-cone), another version than those listed there |
| Slot, forward (`slot_lean`) | 15° | 42° |
| Lid goes in at (`insertion_angle`) | 30° | 30° |
| Opens (`open_angle`) | 105° | 115° |
| Snap at the flats (`flats_overlap`) | 0.2 mm; the current hinge has 0.3 | 0.1 mm |
| Cones (`cone_angle`) | 89°; the current hinge has 88° | 89° |

## How to print and test it

- **Print** the parts the way up they are in the files: the bottom upright, the lid upside down. Without support.
- **Hang** the bottom from a cord of up to 5 mm through its hole, and the weights from the hole in the lid.
- **Add weight** in steps of about 2.5 kg, gently, and wait 10 seconds after each.

## Questions

The model is 3D finite elements, for solid PETG: 2100 MPa, yield at 50 MPa, friction 0.2. It does not break. Its scripts are not in the repository. **The print was PLA,** so its forces are not a prediction for this print.

| Question | How to test | Model, for PETG | Result, in PLA |
|---|---|---|---|
| What do two flats hold? | Add weight until it lets go | slips out at 18 kg | held 19 kg, broke at 20.5 on a bounce |
| What does one flat hold? | The same | slips out at 24 kg | held 18 kg, slipped out at 19 |
| Does it slip out or break, and where? | Look at both parts | both slip out | two flats: an ear broke. One flat: slipped out |

## Observed

| Two flats | |
|---|---|
| 4 kg | the start; a slight lean was noticed later |
| 9.5 kg | some widening right around the hinge, slack being taken up |
| 19 kg | holds |
| 20.5 kg (11 + 9.5) | broke, on a bounce: one ear sheared across a layer line, right through the middle |

| One flat | |
|---|---|
| 5.5 kg | a gap on one side |
| 8 kg | a gap on both sides, not equal |
| 11 kg | the gap is on one side again |
| 18 kg | holds |
| 19 kg | slips out |
| Put together again | holds 11 kg, fails at 16 |

The hinge seemed to hang quite level. Not noted: which side the gaps and the lean were on, and whether the cord was in the middle.

## Concluded

- **Closed, in PLA, the two hold about the same.** With one pair of each, a difference of 1 kg says nothing.
- **Slipping out weakens the one flat:** 18 kg the first time, between 11 and 16 after that.
- **20.5 kg is not what two flats hold at rest.** The bounce added an unknown force. At rest it is 19 kg or more.
- **The ear broke where the model has the most pull across the layers,** in front, level with the axis: about 33 MPa at 18 kg. That is for PETG, but it follows mostly from the force and the shape.
- **Nothing here says what PETG holds,** or how well its layers do. The bottom of the case is meant to be PETG.

## Suspected

- **One ear carried more than the other:** the gaps were uneven and one piece leaned a little. Against it: the hinge seemed to hang quite level. The model loads both ears alike. What a difference costs was not checked.

## For the next test

- The same in PETG, with two or more pairs of each. The hinge has more snap at the flats and sharper cones by now, so to repeat exactly this one, print the files that are here.
- Opening the lid too far was not measured.
