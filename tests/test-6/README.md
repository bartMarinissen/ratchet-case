# test-6: only sockets and their fingers

| | |
|---|---|
| Status | not printed yet |
| Printed version | |
| Printed | |
| Model | `test_6.py` |

![test-6](test.png)

One block of 92 × 37 × 30 mm, 78 cm³ if solid, without lid, hinge or latch:

- **The corner at the right in front of [the 2 × 6 case](../../GRID_LAYOUT.md#the-case-in-3d),** with the pockets for 4 to 8 mm. It is cut out of the model of the case, so everything in it is the same, also the walls to the outside. The curved gap beside the pocket for 8 mm is a piece of the room for the ratchet's head.
- **The pocket for 15 mm,** the same as in the case, but moved next to them. In the case two of its slots are joined with those of the 14 mm pocket. Here they are not.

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

[`piece.stl`](piece.stl), the way up it is in the file, without supports, with a 0.4 mm nozzle and 3 walls or more. With the material, printer and slicer settings of [test-3](../test-3/README.md) it compares best to that one.

## Questions

| Question | How to test | Expected from the model | Result |
|---|---|---|---|
| Are the fingers loose, all the way down? | Before a socket goes in: push each one with a small screwdriver, and look into its slot | At least 0.28 mm of room in front, 0.35 beside and 0.57 behind | |
| Do they stick out as designed? | Measure between opposite fingers | 10.2 mm in the pockets for 4 to 6 mm, 20.5 in that for 15 mm | |
| Do sockets go in easily? | Put each one in a few times, also a bit askew | They land on the ramps, not on the tips | |
| And do they come out easily? | Pull them out with two fingers | About three times the grip of test-3 in the small ones, more in the 15 mm one | |
| Are they held sideways? | Wiggle and shake each one | No play | |
| Is the last bit much stiffer? | Push a socket sideways until it touches the wall | Yes, about 55 times, from 0.15 mm further than stored | |
| Do they stay in upside down? | Turn it over, a hand below it, then shake it | All of them, the 15 mm one too | |
| Does the 8 mm pocket feel like the others? | Compare it to 7 mm: its pairs of fingers are 80° apart instead of 90° | Hardly any difference | |
| Do the fingers last? | Each socket in and out 50 times. Look for white marks | 0.42 % strain stored, 0.84 % flush with the wall | |
| How much grip is lost over time? | Measure between opposite fingers, leave the sockets in for two weeks, and measure again | Not known: it creeps, and that is fine as long as they still hold | |

## Observed

## Concluded

## Suspected

## For the next test
