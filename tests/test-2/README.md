# test-2: pockets without plugs

| | |
|---|---|
| Status | printed: the fingers are stuck, so most questions are open |
| Printed version | [`50576e817758708d99c2b2554e271b1b6e812219`](https://github.com/bartMarinissen/ratchet-case/commit/50576e817758708d99c2b2554e271b1b6e812219), where the files are in `case/test-2/` |
| Printed | `plate_cylinders.3mf`, in PLA and in PETG, on an X2D, another printer than that of test-1 |
| Model | `test_2.py` |

![test-2](test.png)

A small case of 66 × 42 × 43 mm, like test-1, with pockets for the 6, 15 and 4.5 mm sockets, from left to right. They are those of [the 2 × 6 case](../../GRID_LAYOUT.md#the-case-in-3d), with the same depth, width and spring fingers. This differs from that case:

| | Was | Now | Set by |
|---|---|---|---|
| Hexagonal plugs in the pockets | nominal size, half as high | none, a flat floor | `plugs` |
| Snap of the hinges' flats, both sides together | 0.2 mm | 0.3 mm | `flats_overlap` in `Hinge` |
| Where the squeeze of the flats starts, before home | 3.3 mm | 3.2 mm, 80% of the radius | `flats_travel_share`, already the default |
| The same for the points | 2.0 mm | 3.2 mm, 80% of the radius | `points_travel_share`, already the default |
| Rim of the lid at the shadow line | 0.8 mm | 0.9 mm | `rim` in `ShadowLine` |
| Gap between rim and bottom, with the ledge still 1.2 mm | 0.4 mm | 0.3 mm | |
| Fingers in the pocket for 4.5 mm | 7.7 mm below the face | 3 mm higher, and tilted outward by 2° | `raise_by` and `raise_tilt` |

To build it with other values: `uv run --all-groups test_2.py snap=... rim=...`

![Pockets and rim](pockets.png)

**Print** [`plate.3mf`](plate.3mf), in the same way as [test-1](../test-1/README.md#the-piece). The latch is the same as in that print, so an old one fits: leave it out of the plate then. Bottom and lid are both new, and do not fit the old ones, which are 2 mm less deep.

**For barrels of solid plastic** there is [`plate_cylinders.3mf`](plate_cylinders.3mf): the same plate, with a cylinder around each barrel of the lid, 1 mm larger than the hinge. Make both cylinders modifiers in the slicer and give them 100% infill. **Without that they print as solid parts and fill the hinges.** In OrcaSlicer they are parts of the lid. PrusaSlicer opens them as separate objects: first merge them with the lid into one object of several parts.

| Question | How to test | Expected from the model | Result |
|---|---|---|---|
| Do sockets drop in all the way, however they are turned? | Put each one in a few times, turned differently | Nothing left to line up with. The fingers grip it 5.3 mm above the floor, 8.3 in the pocket for 4.5 mm and 10.5 in that for 15 mm | |
| Do they still stand straight and firm? | Shake the case sideways, then turn it upside down without its lid | Only the fingers hold them, as before: the plugs were loose in the sockets | |
| Does the 15 mm socket stay in upside down? | The same | Not sure: the 14 mm one in test-1 only just did, and this one is larger. The lid stops it after 0.5 mm | |
| Are the higher fingers better? | Compare the 4.5 and the 6 mm socket, which are equally wide and high: wiggle their tops, take them out, turn the case upside down | Held higher up, so the top should move less | |
| Does the lid click on more firmly? | Hold it at 30° and press at the hinges | About half more force from the flats. The points press as hard as before, but from earlier on | |
| Do the ears take it? | Take the lid off and on a few times. Look for white marks at the foot of the ears and in the slots | About half more strain from the flats than before | |
| Does the rim clear the bottom everywhere? | Close the lid and look along the front and the sides | 0.3 mm all along. The hinges let the lid shift by 0.125 mm sideways at most | |

## Observed

- **The fingers are stuck,** more of them in PLA, but some in both PLA and PETG, and they do not seem to come loose. The slicer's preview showed the gaps open.
- **The hinge turns tightly,** in PLA, in PETG and with lid and bottom of different materials.
- **Break test, in PETG and in PLA: it broke outside of the hinge,** along the layer lines where the 100% infill ended.

| Measured, in mm | Nominal | PLA | PETG |
|---|---|---|---|
| Pockets for 6 and 4.5 mm, diameter | 12.0 | 11.8 | 11.85 |
| Pocket for 15 mm, diameter | 22.3 | 22.2 | 22.2 |
| Outside of the bottom, left to right | 66.0 | 65.9 | 65.75 |
| Outside of the bottom, front to back | 42.0 | 41.95 | 41.85 |

The pockets were to be measured in the bottom, near the top: the slots of the fingers start 5.7 mm below the face, in the pocket for 4.5 mm already at 2.7. Those in the lid are not round.

## Concluded

- **It shrinks,** by about 0.2% in PLA and 0.4% in PETG. That is rough: 0.05 mm of reading error changes it by 0.3%. Measure a longer print to be sure.
- **Walls are hardly too thick,** 0.01 to 0.02 mm per surface. With the shrinkage that explains the pocket of 22.3 mm. Those of 12 mm are another 0.1 mm smaller, but the flat jaws of a caliper read a small hole up to that much too small.
- **So sizes alone do not close a gap of 0.2 mm** around the fingers. In test-1 fingers with the same gaps came loose straight off the printer. Something else fills them. The seam is suspected, not checked.
- **The tight hinge is not a difference in shrinkage** between lid and bottom. The cones have no clearance in their hollows (`cone_gap`).
- **Solid barrels are strong enough to no longer be the weakest part.** Without that infill they snapped, in test-1. Now it is where solid changes to normal infill: at the edge of the cylinders in `plate_cylinders.3mf`, 1 mm outside the hinge.
- **Lid and bottom have to be of the same material in the 2 × 6 case.** Its outer hinges are 219 mm apart. With 0.2% of difference each is 0.2 mm out of line, and there is 0.125 mm of room beside a knuckle. The rim would lose 0.25 mm of its gap at both ends.
- **Without plugs the pockets for 4 to 6 mm are all the same,** because those sockets are equally wide and high. Only the labels tell them apart.
- **From the model: the firmer snap adds little hold to the closed lid,** 1.15 mm instead of 1.12. The cone gets wider at its wide end, but only one corner of it catches, and the slot opens up a bit towards the outside.

## For the next test

- More room in front of the fingers and at their sides. Behind them it stays 0.5 mm.
- Sharper cones, so that they rub nearer to the axis.
