# test-3: looser fingers and sharper cones

| | |
|---|---|
| Status | printed: all fingers are free, but hold little; the hinge is better, but drags when far open. All questions are answered |
| Printed version | [`4658eba28c5cbab99d804f006efd155a8462d7a0`](https://github.com/bartMarinissen/ratchet-case/commit/4658eba28c5cbab99d804f006efd155a8462d7a0), where the files are in `case/test-3/`. |
| Printed | `plate_cylinders.3mf`, in PLA, on an X2D, with 100% infill in the barrels |
| Model | `test_3.py` |

![test-3](test.png)

The same small case as [test-2](../test-2/README.md), with pockets for the 6, 15 and 4.5 mm sockets, from left to right. Two changes:

| | Was | Now | Set by |
|---|---|---|---|
| Room in front of the fingers and at their sides | 0.2 mm | 0.28 mm; still 0.5 behind | `gap` in `Finger` |
| Cones of the hinges, in hollows of 90° | 89° | 88°, so 0.08 mm of room at their wide end instead of 0.04 | `cone_angle` in `Hinge` |

![Pockets and rim](pockets.png)

**Print** [`plate.3mf`](plate.3mf), or [`plate_cylinders.3mf`](plate_cylinders.3mf) for barrels of solid plastic. That one has a cylinder in each barrel of the lid, exactly as large: 7.8 mm wide and 6 mm long, without the cones. Make both modifiers in the slicer and give them 100% infill. In OrcaSlicer they are parts of the lid. PrusaSlicer opens them as separate objects: first merge them with the lid into one object of several parts. The latch, lid and bottom of test-2 fit too, to compare.

**The slicer was set differently** than for test-2, in four ways at once:

- arc fitting on
- smoothing in the height (z) off
- X-Y hole compensation 0.02 mm
- X-Y contour compensation -0.02 mm

## Questions

| Question | How to test | Expected from the model | Result |
|---|---|---|---|
| Are the fingers loose? | Push each one before a socket goes in | 0.08 mm more room than in test-2 | Yes, all of them |
| Do the sockets stay in upside down? | Turn the case upside down without its lid | The small ones easily, the 15 mm one not | The small ones barely, the 15 mm one not at all |
| Do they stand straight and firm? | Shake the case sideways | Only the fingers hold them | The 15 mm one is not even held well sideways |
| Are the higher fingers better? | Compare the 4.5 and the 6 mm socket, which are equally wide and high | Held 3 mm higher up, so the top should move less | No real difference |
| Do sockets drop in all the way, however they are turned? | Put each one in a few times, turned differently | Nothing to line up with | Yes |
| Does the lid turn easily? | Open and close it, without the latch | The points of the cones press at the axis, where that hardly slows it down | Better than test-2, but not as well as test-1, from the other printer. It drags when far open |
| Is there still no play? | Close the lid and try to shift it | 0.02 mm, if the points print sharp | Yes, no play |
| Does the lid click on more firmly than in test-1? | Hold it at 30° and press at the hinges | About half more force from the flats | Yes |
| Do the ears take it? | Take the lid off and on a few times. Look for white marks at the foot of the ears and in the slots | About half more strain from the flats than in test-1 | Yes, no white marks |
| Does the rim clear the bottom everywhere? | Close the lid and look along the front and the sides | 0.3 mm all along | Yes |

## Observed

- **All fingers are free.** They grip the sockets a lot less than those of test-2, and do almost nothing to the 15 mm socket.
- **The fingers of test-2 may be stiffer to the touch,** but that is hard to feel.
- **The hinge drags when the lid is far open.** The barest hint of it starts at 60°, it is at its most around 75 to 80°, and then stays the same until fully open.
- **No break test** was done on this one.
- **The rim of the lid snakes around the hinges at the back.** It should only run along the very back edge: the hinges close that gap themselves. The earlier tests have this too.

| Measured, in mm | Nominal | test-2, PLA | test-3, PLA |
|---|---|---|---|
| Pocket for 15 mm, diameter | 22.3 | 22.2 | 22.3 |
| Pockets for 6 and 4.5 mm, diameter | 12.0 | 11.8 | 11.8 and 11.84 |
| Outside of the bottom, left to right | 66.0 | 65.9 | 65.85 |
| Outside of the bottom, front to back | 42.0 | 41.95 | 41.92 |
| Between opposite fingers, pocket for 15 mm | 21.4 | | 21.5 and 21.2, roughly: they bend easily |

## Concluded

- **What freed the fingers is not certain:** the gap and the slicer settings changed together. By their numbers, they make it about 0.32 mm in front and at the sides, instead of 0.2.
- **The compensations did about what they should.** A hole should get 0.04 mm wider and the outside 0.04 mm smaller. The outside got 0.03 to 0.05 smaller. The pockets got 0 to 0.1 wider, which is about what a caliper can tell.
- **The fingers stick out about as far as designed,** in the pocket for 15 mm. So that is not why they grip so little there.
- **The design holds a large socket too weakly.** By the model four fingers hold about 40 g, and the 15 mm socket is about 58 g, estimated from its size.
- **The print also grips less than the model says.** The small sockets are about 13 g and should stay in easily. Why they barely do is not known.

## Suspected

**In test-2 most fingers were stuck somewhere down in their slot.** Then only the part above that bends, which is stiffer. It fits the model, for the pocket for 6 mm at 0.2 mm of push, but was not checked on the print:

| Finger | Force |
|---|---|
| Free, as designed | 0.46 N |
| Free, with the two compensations: 0.04 mm thinner, and 0.02 mm less push | 0.38 N |
| Stuck up to 5.5 mm above its root | 0.74 N |
| Stuck up to 8.5 mm above its root | 1.1 N |

**The drag of the hinge comes from the round of the cones,** where it runs along the ear behind the slot. Up to about 30° a flat faces that part of the ear. Then the round slides under it bit by bit: in the model over 22° of the circle with the lid at 45°, 37° at 60°, 52° at 75°, 67° at 90° and 76° fully open. That does not fit entirely: the contact starts earlier than the drag, and goes on growing after the drag has levelled off.

## For the next test

- Fingers that stick out twice as far, 0.9 mm instead of 0.45, which also allows for more variation in the size of sockets. And 0.2 mm thicker.
- What to do about the drag of the hinge is still open.
