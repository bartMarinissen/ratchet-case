# Hinge: where the design stands

23 December 2026

The case gets a snap-in lid hinge of two printed parts, with no pins or screws. The current design has not been test printed. **The slot and insertion angles are still open**: the ones in the code hold poorly when closed, and versions C and D [below](#wider-study-with-the-opening-angle) look better.

## How it works

- The lid has a solid knuckle with a cone on each end. The cones turn in hollows in two ears on the bottom.
- A slot leads into each hollow. Each cone has two flats, so it fits the slot only with the lid held at the **insertion angle**. At any other angle it is too wide.
- The **slot angle** is how far the slot tilts forward or backward from straight up.
- Two snaps let go together at the end: the flats squeeze through the tapered slot, and the cone points run through grooves that get shallower.
- The bevelled rear edges of lid and bottom meet when the lid is fully open, and stop it.

![Current hinge, as in the code](case/hinge_test_flats/hinge.png)

## Settled

| | |
|---|---|
| Diameter | 8 mm |
| Rim (ring of ear around the cone) | 0.9 mm |
| Ears | closed, fully round at the back |
| Snap of the flats | 0.2 mm, both sides together |
| Snap of the points | 0.1 mm, both together |
| Radial clearance | 0.25 mm |
| Side clearance | 0.125 mm |
| Cones | 89° in a 90° hollow, no clearance |

## Open: the angles

*Hold* is how far an ear has to open before the cone gets out by the easiest route. It compares versions and is not a force. *Overhang* is that of the flats when the lid is printed upside down.

| slot angle | insertion angle | opening angle | overhang | hold closed | hold fully open |
|---|---|---|---|---|---|
| 30° forward (in the code) | 15° | 110° | 45° | 0.4 mm | 5.8 mm |
| 12° backward | 15° | 100° | 3° | 0.5 mm | 2.9 mm |
| 12° backward | 57° | 100° | 45° | 2.8 mm | 1.9 mm |
| **7° backward (proposed)** | **52°** | **110°** | **45°** | **2.6 mm** | **2.8 mm** |
| straight up | 45° | 110° | 45° | 2.1 mm | 2.9 mm |

In all five the slot is hidden when closed and the lid's rear wall needs no notches.

![Four of these versions, closed, going in and fully open](case/hinge_test_flats/backward_slot.png)

What limits the choice:

- **Closed hold** depends mostly on the insertion angle. At 15° the closed lid is almost lined up with the slot, whatever the slot angle.
- **Overhang** stays at 45° or less only if slot angle + insertion angle (backward counts as negative) is at most 45° or at least 135°.
- **Notches** in the lid's rear wall are needed once that sum passes 2 × the lid's bevel angle minus 2°, because the ears then pass through the wall ([drawing](case/hinge_test_flats/why_notches.png)). With even bevels that is the opening angle minus 2°. Taking more off the lid and less off the bottom raises it by 2° per degree.
- **Hiding the slot** limits the backward tilt to about 7° at 110° opening, or 12° at 100°.

`hinge_study.py` maps all slot and insertion angles at 110° ([map](case/hinge_test_flats/study.png)). Its hold figures, and "held at other angles" in the checks, only count pulling along or near the slot. They overstate the hold: use `hinge_escape.py` for that.

### Wider study, with the opening angle

Requirements: the slot is hidden when closed, and the lid opens 95° to 120° (more does not allow a flush hinge). Only the hold closed and fully open count. `hinge_sweep.py` covers the three angles, `hinge_ideas.py` new ideas, `hinge_picks.py` the best combinations:

| | slot | insertion | opening | bevel lid / bottom | cone | flats overhang | hold closed | hold open |
|---|---|---|---|---|---|---|---|---|
| A earlier proposal | 7° back | 52° | 110° | 55° / 55° | 2.9 mm | 45° | 2.6 mm | 2.8 mm |
| B narrower | 12° back | 57° | 110° | 55° / 55° | 2.4 mm | 45° | 3.1 mm | 2.6 mm |
| **C as B, opens 120°** | 11° back | 56° | 120° | 55° / 65° | 2.4 mm | 45° | 3.1 mm | 3.4 mm |
| **D forward** | 45° forward | 75° | 120° | 62° / 58° | 2.4 mm | 60° | 3.4 mm | 3.8 mm |
| E further forward | 50° forward | 80° | 120° | 66° / 54° | 2.4 mm | 50° | 3.4 mm | 3.2 mm |
| F as E, opens 110° | 50° forward | 80° | 110° | 66° / 44° | 2.4 mm | 50° | 3.4 mm | 2.1 mm |

![The six versions](case/hinge_test_flats/picks.png)

None needs notches. All pass the checks, except that the slots of E and F lean 5° more than the 45° that prints without support. D, E and F get a warning for the overhang of the flats.

- **Hiding the slot** also limits the insertion angle, to 70° to 80° at any opening angle: beyond that the lid's pocket uncovers the slot.
- **Closed hold** stops growing at about 60° insertion; after that only a narrower slot helps. The thinner cone is weaker, which the hold does not show.
- **Opening further** improves the open hold and costs nothing in closed hold.
- **Uneven bevels** work both ways: less off the lid hides a slot that leans further back (C), more off the lid saves notches with a forward slot (D, E, F). Less off the lid makes the undersides of the ears flatter, so harder to print.
- **Forward slots** leave the lid a thin rear edge, and the ears show from behind.
- **Off-centre flats** halve the length of the overhanging flat, from 1.6 to 0.8 mm, for slightly less hold. Only of use with a forward slot. Not combined with D yet.

## Tried so far

| Version | Printed? | Result |
|---|---|---|
| `hinge.py`: 9 mm, slot at the rear, lid in at 80° | yes | snapped together well |
| `hinge_c_ears.py`: open C-shaped ears, nine variants from `hinge_variants.py` | yes | all snapped, but the ears printed badly and looked bad |
| Closed 9 mm ears, slot straight up, lid in at 45° (`six_pairs.stl`) | no result yet | replaced by the 8 mm version |
| `hinge_flats.py`: the current design | no | passes all checks in the model |

## Next

1. Print C and D, to compare them and to see whether 60° overhang works on such short flats. Their settings (`offset`, `bevel_shift`) are in `Idea` in `hinge_ideas.py`, not yet in `Hinge`.
2. Pick the angles, set them as defaults in `Hinge`, and print a test pair. `test_bottom.stl` and `test_lid.stl` still have the 30° / 15° version.
3. Design the latch on the same snap-in principle.
4. Build the full case, a smooth block with three hinges and two latches sunk in, and subtract the tool negative and labels.

The commands are in the [README](README.md#hinge).
