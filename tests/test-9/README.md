# test-9: the 15 mm socket, with fingers that stick out less and a chamfer

| | |
|---|---|
| Status | printed: the socket goes in better, so these fingers stay. The chamfer goes |
| Printed version | [`a44dc640d76ea8b5e196e0b188321bfed4900795`](https://github.com/bartMarinissen/ratchet-case/commit/a44dc640d76ea8b5e196e0b188321bfed4900795) |
| Printed | `piece.stl`, in PLA, on an X2D, with the slicer settings of [test-3](../test-3/README.md) but without X-Y compensations |
| Model | `test_9.py` |

![test-9](test.png)

A block of 31.5 × 31.5 × 30 mm, 21 cm³ if solid, with only the pocket for 15 mm, as it is in the 2 × 6 case.

## On trial

| | [test-7](../test-7/README.md) | Now | Set by |
|---|---|---|---|
| Fingers stick out of the pocket's wall | 0.9 mm | 0.7 mm | `deep_out` in `FlexCase` |
| So a stored socket pushes them | 0.65 mm | 0.45 mm | |
| Room behind the fingers, at least | 0.57 mm | 0.37 mm | |
| Chamfer around the pocket | none | 0.4 mm wide, 0.8 mm deep | `mouth` and `mouth_deep` in `GridCase` |

The fingers have the same shape, width and tilt. The chamfer is expected to go again, whatever comes out: it is only here because it is free to test.

## How to print it

[`piece.stl`](piece.stl), the way up it is in the file, without supports, with a 0.4 mm nozzle, layers of 0.2 mm and 3 walls or more. With the material, printer and slicer settings of test-7, or the feel cannot be compared.

## Questions

The forces are for all four fingers together, for PETG and with friction of 0.25, which is a guess. PLA is stiffer. Compare them to each other, not to a scale.

| Question | How to test | Expected from the model | Result |
|---|---|---|---|
| Are the fingers loose? | Push each one before the socket goes in | Yes. There is less room behind them than in test-7, but more than in front | |
| Does the socket go in nicely now? | Push it in slowly a few times, here and in test-7 | 3.0 N at most and then 2.0; in test-7 4.8 and then 3.0 | Better than in test-7 |
| Is it still held firmly? | Wiggle and shake it, and turn the block over | Yes, with a third less grip than in test-7 | |
| Does the chamfer help to find the pocket? | Put the socket in without looking, here and in test-7 | It may be 0.65 mm off, instead of 0.25 | |
| Does the chamfer look good? | Look at it from above | Four steps of 0.1 mm | No, it is not liked |

## Observed

- The socket goes in better than in test-7.
- The chamfer is not liked.

## Concluded

- **The fingers stay as they are here:** 0.7 mm out of the wall in the pocket for 15 mm, 0.9 mm in all others.
- **No chamfer** around the pockets.

## Suspected

## For the next test
