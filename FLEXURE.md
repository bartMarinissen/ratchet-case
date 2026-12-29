# Flexures against rattling

Every socket pocket of [the 2 × 6 case](GRID_LAYOUT.md#the-case-in-3d) has four spring fingers that press on the outside of the socket. They are part of its bottom, `case/grid/bottom.stl`; lid and latch have nothing to do with them. The model is `flexure.py`, and `grid_case.py` builds the case with it.

![The fingers](case/grid/fingers.png)

```
uv run --all-groups grid_case.py          # build and check the case, fingers included
uv run --all-groups grid_case.py place    # after a change of the layout, before that: find new places for them, in flexure.csv
uv run --all-groups grid_case.py draw     # pictures of the case, and fingers.png
uv run --all-groups flexure_stress.py     # stress in the fingers by finite elements, writes stress.png
```

Print the bottom in PETG with a 0.4 mm nozzle and 3 walls or more, without supports. This finger is not printed yet. The one before it stuck out half as far, and [held too little in test-3](tests/test-3/README.md#observed).

## Intent

- Only the outside of the sockets is touched.
- Every socket is held firmly in the plane, with the lid open or closed. As firm as the strain allows.
- One finger for all pockets, four in each. Only the 15 mm pocket has it tilted.
- The grip should not depend on a tenth of a millimetre. So the fingers stick out far, and a stored socket pushes them 0.65 mm.
- Strain may go up to about 1 %. The worry there is creep and loss of force, not breaking. Some creep is fine.
- A finger can be pushed flush with the wall.
- The fingers are printed upright, and stay out of sight.

## The finger

One smooth spline, thicker towards the root so that the strain is spread over its length. The longer it is, the less it strains, so it goes on far below the pocket's floor.

| | |
|---|---|
| Width | 4 mm, flat |
| Thickness | 1.4 mm at the contact and at the pocket's floor, 2.8 at the root |
| Height | 22 mm, 7.5 of it above the floor |
| Contact | 5.2 mm above the floor, 7.8 below the bottom's face |
| Sticks out of the pocket's wall | 0.9 mm: 0.25 of room around the socket and 0.65 of push |
| Entry | a straight ramp of 30° from upright. It starts at the pocket's wall, so a socket that is not in the middle lands on it too |
| Gap | 0.28 mm: at 0.2 they got [stuck on one printer](tests/test-2/README.md#observed); 0.5 or more behind and above, as printed, so it can be pushed flush with the wall |
| Fillets at the root | 0.8 mm. The slot is wider there, with a ceiling of 45° |
| Slot past the pocket's wall | 1.8 mm at most |
| Slot's roof | 4.5 mm below the face at the pocket's wall. It leans 60° at most, so it prints without support |
| Case below the slot | 2.2 mm or more |

## Stress

![Stress](case/grid/stress.png)

| | Socket stored, 0.65 mm | Flush with the wall, 0.9 mm |
|---|---|---|
| Force of one finger | 1.51 N | 2.09 N |
| Most on the stretched side, at the fillet | 7.5 MPa, 0.38 % | 10.4 MPa, 0.52 % |
| Most on the pressed side, at the fillet | 8.5 MPa, 0.43 % | 11.8 MPa, 0.59 % |
| Left behind the finger | | 0.06 mm |

The finger before this one had 0.46 N and 0.13 % with a socket stored, and [held too little](tests/test-3/README.md#concluded). The print gripped less than the model said, so use the force only to compare fingers.

`flexure_stress.py` calculates this by finite elements in the plane of the side view: the finger with its fillets and the case around its root, linear, with 2000 MPa for printed PETG and the socket as a force on one point. It first checks itself on a straight beam (within 0.5 % of the textbook) and with smaller triangles (within 2 %). `flexure.py` has a quicker check of the finger as a beam, without fillets: 1.62 N and 0.37 %.

The stretched side is pulled apart across the layers. The limit of 1 % in the checks is a choice, not a measurement.

For another finger, give `width`, `root`, `gap`, `back` or `fillet`; this only prints the numbers:

```
uv run --all-groups flexure_stress.py fillet=0.4
```

## The 15 mm pocket

It is deeper, with only 11.8 mm of case below it. Its fingers are as high in the case as those of the other metric sockets, 10.8 mm above their own floor, and tilted outward by 3°. Otherwise their lower part would be 0.47 mm inside the socket. They have the same force and strain.

## Places

`grid_case.py place` turns the fingers in steps of 2.5° to where all slots keep 0.8 mm (two lines) to each other and to other voids, the hinges and the latch, and 1.2 mm to the outside. Every pocket has four, preferably evenly and on the diagonals.

The pocket for 8 mm is squeezed between the one for 7 mm and the ratchet's head. Its four are not symmetric, and in the lowest 1.2 mm two of its slots have only 0.4 mm between their corners.

## Open

- **None of this finger is printed yet:** the grip, the entry and the creep are from the model or not known.
- **The thin wall** in the pocket for 8 mm.
- **Wider fingers** in larger pockets: more force for the same strain.

Solved: the pockets had a hexagonal plug on their floor, and the fingers grip a socket before it reaches that. So [one that was not in line with it](tests/test-1/README.md#found-the-socket-has-to-line-up-with-the-plug) felt as if it was all the way in. The plugs are gone.

Answered for the finger before this one by [the test print](tests/test-1/README.md#2-the-spring-fingers), with pockets as deep as those of 10 and 15 mm: gaps of 0.2 mm stay open, the slots' roofs come out clean, sockets do not rattle sideways, and the fingers are fine after 50 times in and out.

## What was compared

For the finger before this one, at 0.2 mm of push.

| Variant | Result |
|---|---|
| Three arms along the pocket's wall, 0.6 mm thick and 8 mm long | 0.34 % strain and 0.54 N at 0.2 mm |
| A wall of two lines that bulges into the pocket | far too stiff: 9.5 N or more |
| Helical arms | no room between the pockets |
| Finger of the same thickness all along | 1.7 mm: 0.12 %, but only 0.23 N; the taper gives twice the force for that strain |
| Straight taper with sharp corners | 0.25 % at the root instead of 0.12 % |
| 15 mm: straight inner side instead of the tilt | stays 1.72 mm from the pocket, but only 0.31 N |
