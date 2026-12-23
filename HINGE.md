# Hinge: where the design stands

23 December 2026

The case gets a snap-in lid hinge of two printed parts, with no pins or screws. It has not been test printed. There are two designs:

- **Flush hinge, version H: the one to use.** Nothing sticks out, and the lid opens to 105°. Everything below is about this one, unless it says otherwise. Model: `hinge_flats.py`.
- **[Hinge that sticks out behind](#second-option-a-hinge-that-sticks-out-behind): the second option**, for when the lid has to open to 180° or more. It sticks out 4 mm or more. Model: `hinge_behind.py`.

## How it works

- The lid has a solid knuckle with a cone on each end. The cones turn in hollows in two ears on the bottom.
- A slot leads into each hollow. Each cone has two flats, so it fits the slot only with the lid held at the **insertion angle**. At any other angle it is too wide.
- The **slot angle** is how far the slot tilts forward or backward from straight up.
- Two snaps let go together at the end: the flats squeeze through the tapered slot, and the cone points run through grooves that get shallower.
- The bevelled rear edges of lid and bottom meet when the lid is fully open, and stop it.

![Current hinge, as in the code](case/hinge_test_flats/hinge.png)

## Settled, flush hinge

| | |
|---|---|
| Diameter | 8 mm |
| Rim (ring of ear around the cone) | 0.9 mm |
| Ears | closed, fully round at the back |
| Snap of the flats | 0.2 mm, both sides together |
| Snap of the points | 0.1 mm, both together |
| Radial clearance | 0.25 mm |
| Side clearance | 0.125 mm |
| Cones | 89° in a 90° hollow, no clearance; flats at full width, 2.9 mm |
| Opening angle | 105° |
| Rear bevels | lid 45°, bottom 60° |
| Slot angle | 10° backward |
| Insertion angle | 55° |

## How the angles were chosen

### First comparison, even bevels

*Hold* is how far an ear has to open before the cone gets out by the easiest route. It compares versions and is not a force. *Overhang* is that of the flats when the lid is printed upside down.

| slot angle | insertion angle | opening angle | overhang | hold closed | hold fully open |
|---|---|---|---|---|---|
| 30° forward (first version) | 15° | 110° | 45° | 0.4 mm | 5.8 mm |
| 12° backward | 15° | 100° | 3° | 0.5 mm | 2.9 mm |
| 12° backward | 57° | 100° | 45° | 2.8 mm | 1.9 mm |
| 7° backward | 52° | 110° | 45° | 2.6 mm | 2.8 mm |
| straight up | 45° | 110° | 45° | 2.1 mm | 2.9 mm |

In all five the slot is hidden when closed and the lid's rear wall needs no notches.

![Four of these versions, closed, going in and fully open](case/hinge_test_flats/backward_slot.png)

What limits the choice:

- **Closed hold** depends mostly on the insertion angle. At 15° the closed lid is almost lined up with the slot, whatever the slot angle.
- **Overhang** stays at 45° or less only if slot angle + insertion angle (backward counts as negative) is at most 45° or at least 135°.
- **Notches** in the lid's rear wall are needed once that sum passes 2 × the lid's bevel angle minus 2°, because the ears then pass through the wall ([drawing](case/hinge_test_flats/why_notches.png)). With even bevels that is the opening angle minus 2°. Taking more off the lid and less off the bottom raises it by 2° per degree.
- **Hiding the slot** limits the backward tilt to about 7° at 110° opening, or 12° at 100°, with even bevels.

`hinge_study.py` maps all slot and insertion angles at 110° ([map](case/hinge_test_flats/study.png)). Its hold figures, and "held at other angles" in the checks, only count pulling along or near the slot. They overstate the hold: use `hinge_escape.py` for that.

### Wider study, with the opening angle

Requirements: the slot is hidden when closed, and the lid opens 95° to 120° (more does not allow a flush hinge). Only the hold closed and fully open count. `hinge_sweep.py` covers the three angles, `hinge_ideas.py` new ideas, `hinge_picks.py` checks the versions at 105° opening:

| at 105° | slot | insertion | bevel lid / bottom | flats overhang | slot seen | hold closed | hold open | ears steeper than 60° |
|---|---|---|---|---|---|---|---|---|
| G even bevels | 8° back | 53° | 52.5° / 52.5° | 45° | 0.21 mm | 2.7 mm | 2.7 mm | 0 mm² |
| **H (chosen)** | 10° back | 55° | 45° / 60° | 45° | 0 | 2.7 mm | 2.6 mm | 0 mm² |
| I | 15° back | 55° | 40° / 65° | 40° | 0 | 2.7 mm | 2.6 mm | 3 mm² |
| J | 25° back | 55° | 30° / 75° | 30° | 0 | 2.7 mm | 2.5 mm | 9 mm² |

![The four versions](case/hinge_test_flats/picks.png)

All four pass every check and need no notches. The 0.21 mm of G is a glimpse through the gap between lid and ear.

- **A flatter lid bevel** lets the slot lean further back. That lowers the overhang of the flats and hides the slot better, but the hold stays the same: at 105° it balances at about 55° insertion.
- The bottom's bevel gets steeper by as much, and with it the underside of the ears: harder to print.
- **Narrower flats are ruled out.** They would raise the closed hold to about 3.5 mm, with a thinner cone.
- **Hiding the slot** also limits the insertion angle, to 70° to 80° at any opening angle: beyond that the lid's pocket uncovers the slot.
- **Closed hold** stops growing at about 60° insertion; after that only a narrower slot helps. The thinner cone is weaker, which the hold does not show.
- **Opening further** improves the open hold and costs nothing in closed hold.
- **Uneven bevels** work both ways: less off the lid hides a slot that leans further back, more off the lid saves notches with a forward slot. Less off the lid makes the undersides of the ears flatter, so harder to print.
- **Forward slots** leave the lid a thin rear edge, and the ears show from behind.
- **Off-centre flats** halve the length of the overhanging flat, from 1.6 to 0.8 mm, for slightly less hold. Only of use with a forward slot.

## Tried so far

| Version | Printed? | Result |
|---|---|---|
| `hinge.py`: 9 mm, slot at the rear, lid in at 80° | yes | snapped together well |
| `hinge_c_ears.py`: open C-shaped ears, nine variants from `hinge_variants.py` | yes | all snapped, but the ears printed badly and looked bad |
| Closed 9 mm ears, slot straight up, lid in at 45° (`six_pairs.stl`) | no result yet | replaced by the 8 mm version |
| `hinge_flats.py`: the current design | no | passes all checks in the model |

## Second option: a hinge that sticks out behind

The flush hinge above is preferred. This one opens to 180° or more instead of 105°, and holds better when fully open. In return it sticks out behind the case, and its round undersides print worse. The snap and the 8 mm diameter are the same. Model: `hinge_behind.py`; nothing is printed.

Requirements:

- The axis lies 1 mm behind the case's rear wall. The opening angle is whatever follows.
- The outside of the ears is a plain cylinder: no added flats, tapers or flanges. A little weaker is fine.
- The rear walls stay straight.
- As before: the slot is hidden when closed, the flats keep their full width, and only the hold closed and fully open counts.

The current version, with a lid of 12 mm and a bottom of 24 mm (roughly the heights of the tool layout):

| | |
|---|---|
| Sticks out | 5 mm (8 mm hinge) |
| Opens | 189.5°, until the lid's rear edge meets the bottom's wall |
| Slot | 60° forward; a 0.3 mm glimpse of it shows through the gap above the ears |
| Insertion angle | 55° |
| Hold closed / open | 2.7 / 5.0 mm |

![Closed](case/hinge_test_behind/closed.png)

![Other distances of the axis](case/hinge_test_behind/axis_out.png)

- **Printing:** the round undersides of ears and knuckle are the worst overhang, not the slot or the flats ([below](#overhang)).
- **On a table** the lid's front edge touches first, at about 188° for a case 87 mm deep.

### Set by the distance of the axis

`axis_out` is the distance from the rear wall to the axis. The rest follows from it:

| axis_out | sticks out | opens | slot, forward |
|---|---|---|---|
| 0 mm (K) | 4 mm | 180° | 45° |
| 1 mm | 5 mm | 189.5° | 60° |
| 2 mm | 6 mm | 199° | 75° |

The slot angle is 45° + 15° per mm, which hides the slot equally well at 0, 1 and 2 mm. Lid of 12 mm, bottom of 24 mm.

**No stop bump under the hinge.** When the lid is forced too far, it turns on its far rear edge, about 11 mm from the axis. That is what we want: a bump just under the ears halves that distance and so doubles the pull on the hinges.

### Overhang

![Overhang of both parts as printed](case/hinge_test_behind/overhang.png)

How far a 0.2 mm layer reaches out past the one below it, at worst:

| | axis_out 0 | axis_out 1 mm |
|---|---|---|
| Underside of the ears | 1.2 mm | 2.3 mm |
| Underside of the knuckle | 0.9 mm | 1.9 mm |
| Flats of the cones | 1.3 mm | 0.5 mm |
| Slot in the ears | 45°, none | 0.3 mm |

Under ears and knuckle only the first layer is that bad; the next reaches 0.5 to 0.6 mm.

## Next

1. Print the flush hinge's test pair, `test_bottom.stl` and `test_lid.stl` in `case/hinge_test_flats/`.
2. Design the latch on the same snap-in principle.
3. Build the full case, a smooth block with three hinges and two latches sunk in, and subtract the tool negative and labels.

The commands are in the [README](README.md#hinge).
