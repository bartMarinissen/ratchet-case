# test-7: how a socket goes in, with two new fingers

| | |
|---|---|
| Status | printed: the new finger feels nice on the 4 mm socket. On the 15 mm one it is better, but still too stiff. The lower one is worse than that of test-6 |
| Printed version | [`31eddc8908235f5d87da9c9b93f830ef1512ee3d`](https://github.com/bartMarinissen/ratchet-case/commit/31eddc8908235f5d87da9c9b93f830ef1512ee3d) |
| Printed | `piece.stl`, with the slicer settings of [test-3](../test-3/README.md) but without X-Y compensations. Material and printer not confirmed; planned as test-6: PLA, on an X2D |
| Model | `test_7.py` |

![test-7](test.png)

A block of 64.5 × 31.5 × 30 mm, 48 cm³ if solid, with three pockets. Dots in its face tell the two for 4 mm apart:

| Pocket | Finger |
|---|---|
| 15 mm | new |
| 4 mm, **one dot** | new |
| 4 mm, **two dots** | new, but lower: no higher than in test-6 |

## On trial

In [test-6](../test-6/README.md) the resistance built up and then vanished. [The new finger](../../FLEXURE.md#pushing-a-socket-in) rounds off slowly to where it sticks out most. All fingers stick out 0.9 mm, as in test-6.

| | test-6 | New | New, but lower |
|---|---|---|---|
| Top of the finger, below the face | 5.5 mm | 4.5 mm | 5.5 mm |
| Sticks out most, below the face | 7.8 mm | 7.6 mm | 8.6 mm |
| Strain, 4 mm socket stored | 0.42 % | 0.42 % | 0.47 % |
| Strain, flush with the wall | 0.84 % | 0.85 % | 0.92 % |
| Set by | | `spline` in `Finger` | `lowered()` in `test_7.py` |

The lower one has the same top, 1 mm further down. So the finger is shorter below it, and a bit stiffer.

## How to print it

[`piece.stl`](piece.stl), the way up it is in the file, without supports, with a 0.4 mm nozzle and 3 walls or more. With the material, printer and slicer settings of test-6, or the feel cannot be compared.

## Questions

The forces are for all four fingers together, with friction of 0.25, which is a guess. Compare them to each other, not to a scale.

| Question | How to test | Expected from the model | Result |
|---|---|---|---|
| Are the fingers loose? | Push each one before a socket goes in | Yes, with the same room as in test-6 | |
| Does the 15 mm socket go in nicely now? | Push it in slowly a few times, here and in test-6 | 4.8 N at most and then 3.0; in test-6 7.2 and then 3.0. No sudden drop | Better, but still too stiff |
| Does the 4 mm socket, with one dot? | The same | 2.1 N at most and then 1.4; in test-6 3.3 and then 1.4 | Yes, it feels nice |
| And with two dots? | The same | 2.6 N at most and then 1.7 | No, worse than in test-6 |
| Which one of these two is nicer? | One after the other, without looking at the dots | Hardly any difference. Two dots takes about a fifth more force | One dot, clearly |
| Can layer lines be felt? | Push slowly, and listen | No: a step is 0.12 mm at most where the socket first touches, with layers of 0.2 mm | |
| Do they hold as firmly as in test-6? | Wiggle them, and turn the block over | One dot and 15 mm: the same. Two dots: a bit firmer | |
| Do sockets go in when held askew? | Tilt them a bit, and start on one side | Yes, they land on the slopes and not on the tips | |

## Observed

- One dot feels nice.
- The 15 mm socket goes in better than in test-6, but still too stiffly.
- Two dots feels worse than the finger of test-6.

## Concluded

- **The new finger stays, with its extra height.** The lower one is not worth it.
- **The model does not predict the feel of two dots.** By its peak and its fall it should be nicer than test-6: 2.6 N against 3.4 at most, and a gentler fall.

## Suspected

- The force at which a socket slides on may count for the feel too, and not only the peak. Two dots is the only finger for 4 mm where that went up, from 1.4 to 1.7 N. For the 15 mm socket it stayed the same, at 3.0 N, about twice that of the 4 mm one.
- All forces here are for PETG. PLA is stiffer, perhaps 1.5 times.

## For the next test

- Fingers that stick out a bit less in the pocket for 15 mm.
