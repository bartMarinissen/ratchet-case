# Flexures against rattling

Every socket pocket of [the 2 × 6 case](GRID_LAYOUT.md#the-case-in-3d) has four spring fingers that press on the outside of the socket. They are part of its bottom, `case/grid/bottom.stl`; lid and latch have nothing to do with them. The model is `flexure.py`, and `grid_case.py` builds the case with it.

![The fingers](case/grid/fingers.png)

```
uv run --all-groups grid_case.py          # build and check the case, fingers included
uv run --all-groups grid_case.py place    # after a change of the layout, before that: find new places for them, in flexure.csv
uv run --all-groups grid_case.py draw     # pictures of the case, and fingers.png
uv run --all-groups flexure_stress.py     # stress in the fingers by finite elements, writes stress.png
```

Print the bottom in PETG with a 0.4 mm nozzle and 3 walls or more, without supports. This case is not printed yet, but the same fingers [work well in a test print](tests/test-1/README.md#2-the-spring-fingers).

## Intent

- Only the outside of the sockets is touched.
- A stored socket pushes each finger out by 0.2 mm. That is given. Then as little strain as possible, and after that a force that is good enough.
- The fingers are printed upright, and stay out of sight.

## The finger

One smooth spline, thicker towards the root so that the strain is spread over its length. The longer it is, the less it strains, so it goes on far below the pocket's floor.

| | |
|---|---|
| Width | 4 mm, flat |
| Thickness | 0.95 mm at the contact, 1.35 at the pocket's floor, 2.8 at the root |
| Height | 21 mm, 6.65 of it above the floor |
| Contact | 5.3 mm above the floor, 7.7 below the bottom's face |
| Sticks out of the pocket's wall | 0.45 mm: 0.25 of room around the socket and 0.2 of push |
| Gap | 0.28 mm: at 0.2 they got [stuck on one printer](tests/test-2/README.md#observed); 0.5 behind and above, so it can be pushed flush with the wall. Below where the finger reaches back furthest, the slot's back is one straight wall (`straight`; the tests up to test-3 still follow the finger) |
| Fillets at the root | 0.8 mm. The slot is wider there, with a ceiling of 45° |
| Slot past the pocket's wall | 1.72 mm at most |
| Slot's roof | 5.7 mm below the face at the pocket's wall. It leans 60° at most, so it prints without support |
| Case below the slot | 2.2 mm or more |

## Stress

![Stress](case/grid/stress.png)

| | Socket stored, 0.2 mm | Flush with the wall, 0.45 mm |
|---|---|---|
| Force of one finger | 0.46 N | 1.02 N |
| Most on the stretched side, at the fillet | 2.3 MPa, 0.11 % | 5.1 MPa, 0.26 % |
| Most on the pressed side, at the fillet | 2.6 MPa, 0.13 % | 5.8 MPa, 0.29 % |
| Left behind the finger | | 0.02 mm |

That force turned out [too little for a large socket](tests/test-3/README.md#concluded) in test-3.

`flexure_stress.py` calculates this by finite elements in the plane of the side view: the finger with its fillets and the case around its root, linear, with 2000 MPa for printed PETG and the socket as a force on one point. It first checks itself on a straight beam (within 0.5 % of the textbook) and with smaller triangles (within 1 %). `flexure.py` has a quicker check of the finger as a beam, without fillets: 0.49 N and the same strain.

The stretched side is pulled apart across the layers. The limit of 0.5 % in the checks is an estimate, not a measurement.

For another finger, give `width`, `root`, `gap`, `back` or `fillet`; this only prints the numbers:

```
uv run --all-groups flexure_stress.py fillet=0.4
```

| Fillet | Strain on the stretched side, socket stored |
|---|---|
| 0.2 mm | 0.19 % |
| 0.4 mm | 0.15 % |
| 0.8 mm | 0.11 % |

## The 15 mm pocket

It is deeper, with only 11.8 mm of case below it. Its fingers are as high in the case as those of the other metric sockets, 10.8 mm above their own floor, and tilted outward by 3°. Otherwise their lower part would be 0.47 mm inside the socket. They have 0.43 N and the same strain; their slots reach 2.7 mm past the wall at the root.

## Places

`grid_case.py place` turns the fingers in steps of 5° to where they fit. It prefers four fingers, evenly, on the diagonals, and falls back to three. In this layout all pockets have four, 90° apart or up to 15° off that. The slots:

- **never overlap,** so every finger keeps its own gap all around;
- **keep 0.8 mm (two lines) to each other beside the pockets.** Between two pockets there is only a thin web, and it is held by the wall between their slots;
- keep 0.8 mm to other voids, the hinges and the latch, and 1.2 mm to the outside.

**Below the pockets' floors they may come closer.** Those walls carry nothing, because the fingers stand on the case below them, and it is solid all around. Where a wall would be thinner than 0.8 mm, a round hole of 2 mm joins the two slots (`FlexCase.holes`), with a point on top so it prints without support. That is in eight places, at the feet of fingers in the pockets for 6 to 8 mm, where the wall would be 0.40 to 0.75 mm. They are 2 mm high, out of sight, and 2 mm or more from anything else. Not printed yet: the test pieces have none.

Joining slots beside the pockets as well was tried, with windows, holes and longer slots. It cuts the web between the pockets loose, and is not needed.

## Open

- **The plug in the pockets:** the fingers grip a socket before it reaches the plug, so [one that is not in line with it](tests/test-1/README.md#found-the-socket-has-to-line-up-with-the-plug) feels as if it is all the way in. Pockets without plugs are on trial in [a test print](tests/test-2/README.md).
- **Heavy sockets:** the 14 mm one in the test, about 40 g, only just stays in upside down.
- **The force** was not measured: stiffness of a print can differ a lot from the 2000 MPa. It felt about right.

Answered by [the test print](tests/test-1/README.md#2-the-spring-fingers), with pockets as deep as those of 10 and 15 mm: gaps of 0.2 mm stay open, the slots' roofs come out clean, sockets do not rattle sideways, and the fingers are fine after 50 times in and out.

## What was compared

| Variant | Result |
|---|---|
| Three arms along the pocket's wall, 0.6 mm thick and 8 mm long | 0.34 % strain and 0.54 N at 0.2 mm |
| A wall of two lines that bulges into the pocket | far too stiff: 9.5 N or more |
| Helical arms | no room between the pockets |
| Finger of the same thickness all along | 1.7 mm: 0.12 %, but only 0.23 N; the taper gives twice the force for that strain |
| Straight taper with sharp corners | 0.25 % at the root instead of 0.12 % |
| 15 mm: straight inner side instead of the tilt | stays 1.72 mm from the pocket, but only 0.31 N |
