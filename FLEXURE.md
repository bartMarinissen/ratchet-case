# Flexures against rattling

Every socket pocket of [the 2 × 6 case](GRID_LAYOUT.md#the-case-in-3d) has four spring fingers that press on the outside of the socket. They are part of its bottom, `case/grid/bottom.stl`; lid and latch have nothing to do with them. The model is `flexure.py`, and `grid_case.py` builds the case with it.

![The fingers](case/grid/fingers.png)

```
uv run --all-groups grid_case.py          # build and check the case, fingers included
uv run --all-groups grid_case.py place    # after a change of the layout, before that: find new places for them, in flexure.csv
uv run --all-groups grid_case.py draw     # pictures of the case, with fingers.png and fingers_top.png
uv run --all-groups flexure_stress.py     # stress in the fingers by finite elements, writes strain.png
```

Print the bottom in PETG with a 0.4 mm nozzle and 3 walls or more, without supports. The tests of these fingers were in PLA, which is stiffer.

This is the finger that was chosen after three test prints: [test-6](tests/test-6/README.md) for how far it sticks out and its width, [test-7](tests/test-7/README.md) for its top, and [test-9](tests/test-9/README.md) for the 15 mm pocket.

## Intent

- Only the outside of the sockets is touched.
- Every socket is held firmly in the plane, with the lid open or closed. As firm as the strain allows.
- One side view for all pockets, four fingers in each, as two opposed pairs. Only the 15 mm pocket has it tilted, and further outward. A larger pocket has wider ones: more force for the same strain.
- The grip should not depend on a tenth of a millimetre. So the fingers stick out far, and a stored socket pushes them 0.65 mm, or 0.45 in the 15 mm pocket.
- Strain may go up to about 1 %. The worry there is creep and loss of force, not breaking. Some creep is fine.
- A finger can be pushed flush with the wall. Just before that its tip meets the back of the slot, so the last bit is much stiffer.
- The fingers are printed upright, and stay out of sight.

## The finger

One smooth spline, thicker towards the root so that the strain is spread over its length. The longer it is, the less it strains, so it goes on far below the pocket's floor.

| | |
|---|---|
| Width | flat, 3.5 mm in the smallest pockets and 8 mm in the 15 mm one. In between it is linear in the pocket's radius |
| Thickness | 1.4 mm at the contact and at the pocket's floor, 2.8 at the root |
| Height | 23 mm, 8.5 of it above the floor |
| Contact | 5.4 mm above the floor, 8.1 below the bottom's face |
| Sticks out of the pocket's wall | 0.9 mm: 0.25 of room around the socket and 0.65 of push. In the 15 mm pocket [0.7 mm](#the-15-mm-pocket) |
| Entry | leans at most 30° from upright, and rounds off slowly to where it sticks out most: [see below](#pushing-a-socket-in). It starts behind the pocket's wall, so a socket that is not in the middle lands on it too |
| Gap beside it | 0.35 mm: at 0.2 they got [stuck on one printer](tests/test-2/README.md#observed) |
| Slot, in front | one flat wall that leans, 0.28 mm from the finger at the pocket's floor and up to 0.8 further down |
| Slot, at the back | one flat, upright wall, 1.65 mm behind the pocket's wall, and at least 0.56 mm behind the finger as printed |
| Tip | meets that wall when the finger is pushed 0.8 mm, `stop`. From there on it is a lever |
| Fillets at the root | 0.8 mm. They fill the slot's lower end, front to back |
| Slot's roof | 3.3 mm or more below the face at the pocket's wall, 2.75 in the 15 mm pocket. It leans 60° at most, so it prints without support |
| Case below the slot | 2.0 mm, the least that `under` allows. So the sockets cannot stand any lower, unless the case gets higher |

## Pushing a socket in

![Force to push a socket in](case/grid/insertion.png)

While a socket's edge is on the entry, it bends the fingers and rubs. After that it only rubs. On a straight ramp the bending takes the most force right at its end, so there the resistance vanishes. The entry now rounds off slowly, so that part fades out. The tip is 1 mm higher for that.

| All four fingers | Peak | Then slides at | Steepest fall |
|---|---|---|---|
| 15 mm, finger of test-6 | 7.2 N | 3.0 N | 10.1 N per mm |
| 15 mm, finger of test-7 | 4.8 N | 3.0 N | 1.7 N per mm |
| 15 mm, now | 3.0 N | 2.0 N | 1.2 N per mm |
| 4 mm, finger of test-6 | 3.3 N | 1.4 N | 4.2 N per mm |
| 4 mm, now | 2.1 N | 1.4 N | 0.6 N per mm |

This takes the finger for a spring, with friction 0.25 (assumed) and the leverage of the slope: down = sideways × (tan a + 0.25) / (1 − 0.25 tan a), with a the angle from upright. With friction of 0.15 or 0.35 the forces differ, but the fall is as gentle. The sockets have a sharp corner at their lower edge: a curve of 0.1 mm wide, 0.2 on the 15 mm one, that stops at 45°. The shape was searched for with a script that is not in the repository: least steep, the fall counting twice as much as the rise, and 15 mm for 70 %.

## Strain

![Strain](case/grid/strain.png)

| | Socket stored | Flush with the wall |
|---|---|---|
| **Smallest pockets:** push | 0.65 mm | 0.9 mm |
| Force of one finger | 1.3 N | 13 N |
| Most strain on the stretched side | 0.38 %, at the fillet | 0.78 %, just below the contact |
| Most strain on the pressed side, at the fillet | 0.42 % | 0.84 % |
| Left behind the finger, below its contact | | 0.11 mm |
| **15 mm pocket:** push | 0.45 mm | 0.7 mm |
| Force of one finger | 1.9 N | 23 N |
| Most strain, at the fillet | 0.28 % | 0.60 % |
| Left behind the finger, below its contact | | 0.07 mm |

**The tip as a lever.** Up to 0.8 mm of push it bends freely. Then the tip is held, and it is about 60 times as stiff. A socket is stored at 0.65 mm, so it does not get there unless it is pushed aside. Where the tip meets the wall decides the strain when flush (calculated for the finger of test-6):

| Tip meets the wall at | Strain, flush with the wall |
|---|---|
| 0.8 mm | 0.84 % |
| 0.75 mm | 1.2 % |
| 0.7 mm | 1.6 % |

The first finger had 0.46 N and 0.13 % with a socket stored, and [held too little](tests/test-3/README.md#concluded). The print gripped less than the model said, so use the force only to compare fingers.

`flexure_stress.py` calculates this by finite elements in the plane of the side view: the finger with its fillets and the case around its root, linear, with 2000 MPa for printed PETG and the socket as a force on one point. Once the tip meets the slot's back it is held there, but can slide up and down. It first checks itself on a straight beam (within 0.5 % of the textbook) and with smaller triangles (within 5 %). `flexure.py` has a quicker check of the finger as a beam, without fillets: 0.37 % with a socket stored.

The stretched side is pulled apart across the layers. The limit of 1 % in the checks is a choice, not a measurement.

For another finger, give `root`, `gap`, `stop` or `fillet`; this only prints the numbers:

```
uv run --all-groups flexure_stress.py fillet=0.4
```

## The 15 mm pocket

It is deeper, with only 11.8 mm of case below it. Its fingers do not go down with its floor: they press 10.6 mm above it, 0.5 mm higher in the case than those of the other sockets, and are tilted outward by 3°. Otherwise their lower part would be 0.47 mm inside the socket.

They stick out 0.7 mm instead of 0.9, `deep_out`, because in [test-7](tests/test-7/README.md) the socket still went in too stiffly. In [test-9](tests/test-9/README.md) it goes in better. That takes a third off the grip and more off the peak. Only the fingers and the front of their slots are 0.2 mm further outward. The back of the slots stays, as there is no wall to spare: so there is 0.37 mm behind the finger as printed, and the tip meets the back at 0.65 mm of push.

Without the tilt they would have to stand at least 0.5 mm further outward, and then only a fifth of the grip is left.

## The adapter

It has the same fingers, 4.8 mm wide: a wider one does not fit beside the latch. It stands on its stud, so the floor of the lower hole sets its height, as high as the sockets. The shoulder above that hole stays clear of it.

The fingers go up and down with that shoulder, `adapter_shoulder`. In [test-6](tests/test-6/README.md) they hold it tightly, but only over the last 2 mm or so. Now it stands 1.75 mm higher or more, so its fingers are 1 mm higher too. That is as high as they can go: 1.26 mm of case is left above their slots at the pocket's edge. This pocket is not printed yet.

## Places

![The fingers from above](case/grid/fingers_top.png)

`grid_case.py place` turns the fingers in steps of 2.5°. Every pocket has two opposed pairs, preferably evenly and on the diagonals. Slots never overlap, and keep 0.8 mm (two lines) to other voids, the hinges and the latch, and 1.2 mm to the outside.

**Set by hand:** the 4 and 6 mm pockets. `place` joins their slots with those next to them, and does not see that only 48 % of a tip's wall is left then. Now just the pair that is nearest to the case's right side is turned by 5°, away from the rounded edge. Running `place` again overwrites this, and the places of the adapter's fingers too.

**Joined slots.** Where two slots would have less than 0.8 mm between them, the wall between them goes, as far as it is thinner than 1.2 mm. It goes from the root up to where the slots' roofs start, and the opening has a pointed roof that prints without support. There are five, between 9, 10 and 11 mm and between 14 and 15 mm, and no cavity has more than two slots. The tip needs the slot's back: at least 59 % of its width still has it.

**Why 3.5 to 8 mm.** With 3.5 the crowded pocket for 8 mm has its pairs 80° apart, without joined slots of its own. At the other end 11 mm still fits and 12 does not. But then the pairs of the 15 mm pocket have to be closer together, and it gets weaker sideways:

| Widest finger | 15 mm pocket, pairs apart | Its weakest direction sideways |
|---|---|---|
| 8 mm | 85° | 1.83 times four even ones of 4 mm |
| 9 mm | 75° | 1.67 |
| 10 mm | 67.5° | 1.54 |
| 11 mm | 65° | 1.59 |

## Open

- **The adapter's pocket** is not printed yet with this height and these fingers.
- **Creep** is not known yet.
- **The new top** was only tried on the 4 and the 15 mm socket. Test-6 also had 4.5 to 8 mm and the three 12-points, with the old top and the same widths. The pockets for 9 to 14 mm and the imperial 6-points were never printed with fingers like these.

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
