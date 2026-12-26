# Hinge: where the design stands

26 December 2026

The case gets a snap-in lid hinge of two printed parts, with no pins or screws. The flush hinge, as version H, was printed and [broken on purpose](#break-test-the-slot-moved-forward); version L is the answer to that and is not printed yet. There are two designs:

- **Flush hinge, version L: the one to use.** Nothing sticks out, and the lid opens to 105°. Everything below is about this one, unless it says otherwise. Model: `hinge_flats.py`.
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
| Rear bevels | even, 52.5° on lid and bottom |
| Slot angle | 60° forward: its lower side runs just above the top of the body |
| Insertion angle | 55° |
| Overhang | 60° in the slots, bottom printed upright; 65° on the flats, lid printed upside down |

## Break test: the slot moved forward

Of all ways to force the hinge, opening the lid too far is the weakest. In version H (slot 10° backward, bevels 45° and 60°) that broke the rear corners of the slots.

- **Why there:** the lid then turns on the outer edge of its rear bevel, which pulls the cones out square to the bevels: to the rear and 30° up in version H. The slot's rear corner was only 22° further round the ear, and the edge of the cone reached 5° past it.
- **Slot far forward:** in version L it leans 60° forward. Its rear corner is then 85° from the pull, and the ear is closed all around the rear and the top. In front, solid body takes the ear's place; a nib of 0.55 mm is left of it.
- **How far it can go:** at 65° the slot's lower side is level with the top of the body, at 68° it cuts into it. L stays 5° short of level.
- **Even bevels:** the closed lid hides a forward slot anyway, so the bevels need not differ. The lid now turns on an edge further from the axis, 6.6 mm instead of 5.7, so the same force on the lid pulls 14% less on the hinges.

Compared with version H, for the same force on the lid opened too far. Hold and overhang are explained [below](#first-comparison-even-bevels).

| slot | insertion | rear corner of the slot | foot of the ear | hold closed | hold open |
|---|---|---|---|---|---|
| 10° back (H, broke) | 55° | | | 2.7 mm | 2.6 mm |
| 10° forward | 45° | 35 to 40% less | 20 to 25% less | 2.1 mm | 3.4 mm |
| **60° forward (L)** | 55° | **over 80% less** | **half** | 2.7 mm | 5.4 mm |
| 65° forward | 55° | over 80% less | half | 2.7 mm | 5.4 mm |

What it costs:

- **Overhang.** In layers of 0.2 mm, the ceiling of the slots reaches up to 0.46 mm past the layer below, and the cones' flats up to 0.64 mm. Nothing starts in the air. If the flats sag, the cones get thicker and the snap harder.
- **A harder snap.** The rear half of the ear now does nearly all the bending: 30% more force and 15 to 25% more strain than in H, for the same 0.2 mm. `flats_overlap=0.17` would bring the strain back to about that of H.
- **Higher openings in the lid's rear wall,** above the ears: 1.2 mm more than the bevel takes off. The ears pass there when the lid goes on. The slots still do not show.
- **A groove in the bottom,** in front of each hinge: the knuckle's way in, 6.25 mm wide, up to 12.3 mm from the back of the case, getting shallower.
- **The lid only goes on while the case is empty.** It goes on from the front, only 30° down, so the tools near the hinges are in its way. Once it is on, it turns freely with all tools in.
- **The tip of the hollow** gains nothing: the stress there is the same as in H or up to 15% more, and it is the highest anywhere in the calculation. It is a sharp point there, which exaggerates it, but look there first if L breaks.

The stresses are calculated with 3D finite elements, for solid material without friction, and not tested. They only compare versions. For H they put the highest stress at the foot of the ear and the tip of the hollow, not at the corner that broke: that one is loaded mostly in shear along the print's layers, which are weaker than solid material. The script is not kept here. The hold did not foresee the break either: it takes the ears as rigid.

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

These are from before the break test. In all five the slot is hidden when closed and the lid's rear wall needs no notches.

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
| H (broke) | 10° back | 55° | 45° / 60° | 45° | 0 | 2.7 mm | 2.6 mm | 0 mm² |
| I | 15° back | 55° | 40° / 65° | 40° | 0 | 2.7 mm | 2.6 mm | 3 mm² |
| J | 25° back | 55° | 30° / 75° | 30° | 0 | 2.7 mm | 2.5 mm | 9 mm² |
| **L (chosen)** | 60° forward | 55° | 52.5° / 52.5° | 65° | 0 | 2.7 mm | 5.4 mm | 0 mm² |

![The five versions](case/hinge_test_flats/picks.png)

All five pass every check. L has warnings for the overhang of its slots and flats, and a notch of 1.2 mm in the lid's rear wall; the others need none. The 0.21 mm of G is a glimpse through the gap between lid and ear.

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
| `hinge_flats.py`, version H: slot 10° backward | yes | forced past its stop, the slots' rear corners broke |
| `hinge_flats.py`, version L: slot 60° forward, the current design | no | passes all checks in the model |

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

## Latch: how it attaches to the lid

### Version "slot-less" (locked)

Model in `latch.py`, output in `case/latch_slot-less/`; not printed. How it holds the case shut is left for later: the lower part is only a plain plate.

![The latch on the lid](case/latch_slot-less/latch.png)

- The hinge turned inside out. The latch lies in a recess in the lid's front, flush with it, and is as wide as the recess (40 mm).
- Fixed cones on the side walls of the recess point inward, into hollows in the ends of the latch. The slots are in the latch.
- The axis is 4.25 mm above the parting plane, so cones and hollows are entirely in the lid. Size and snap are those of the hinge.
- The outlines are circles and lines tangent to them. Latch: a circle of 8 mm, its front face, and a 45° line down to the plate; a flat along the top edge makes a corner with the front, 0.14 mm outside the circle. Recess: a circle 0.25 mm clear of that corner, the stop, and a straight back.

| | |
|---|---|
| Insertion angle | -45°: swung inward, with the lid open or loose |
| Tilt of the cones' flats | 45°, top to the rear; the most that prints without support |
| Slot in the latch | at 90° to its body; faces the back of the recess when closed, so it does not show |
| Swing | 110°, stopped by the lid above the recess; with the clearance it touches at about 114° |

**Why it stops at 110°:** at 135°, half a turn from the insertion angle, slot and flats line up again. The lid above the recess stops the latch before that, and also blocks the way out. Hold in mm:

| stop | closed | 30° | 60° to 80° | 90° | 100° | 110° | 120° | lid's front edge |
|---|---|---|---|---|---|---|---|---|
| 100° | 2.1 | 2.8 | over 4 | 4.9 | 4.2 | | | 2.6 mm |
| **110°** | 2.1 | 2.8 | over 4 | 4.9 | 4.2 | 3.6 | | 1.6 mm |
| 120° | 2.1 | 2.8 | 3.6 or more | 4.9 | 4.2 | 3.6 | 3.3 | 0.4 mm |
| none, open at the top (180°) | 2.1 | 2.8 | 2.8 | 2.1 | 1.7 | 2.5 | 3.3 | |

Tried before:

- **Outward insertion angles** (45° to 90°): the slot shows from the front.
- **Swinging 180°**: with upright flats the latch lifts out at 135° (hold 0.2 mm); 30° tilt gives 1.0 mm at the weakest point, 45° gives 1.7 mm.
- **Insertion at -30°**: closed hold drops to 1.0 mm. Beyond about -47° the latch runs into the lid behind the recess.

**Printing**, without support:

- **Lid, upside down:** the cones grow out of the side walls at 45° and their flats lean 45°. In layers of 0.2 mm nothing reaches more than 0.21 mm past the layer below, and nothing starts in the air.
- **Latch, on its front:** the flat along the top edge overhangs 60°, which is good enough there because nothing depends on its exact size. A fully round edge would start level with the bed.

Still unsure: the ends of the latch are backed by a solid bar and the cones by the lid's walls, so both give less than the hinge's ears. The same overlaps may snap harder.

### Version with flexing ears

Model in `latch_flex.py`, output in `case/latch_flex/`; not printed. For PETG. Angles and stop are those of "slot-less"; the axis is lower and the body thicker.

![Latch and lid](case/latch_flex/parts.png)
![Side profiles](case/latch_flex/positions.png)
![Going on, and the flange](case/latch_flex/working.png)

- Two slits in the front of the latch, 2.3 mm wide and 19 mm down from the axis, cut its ends loose. Each end is an ear on a leg that bends inward.
- **The slits zigzag:** below the ear they jog outward at 30°. So the ear is 6.0 mm thick, for the hollow and the dip behind it, and the leg 4.5 mm.
- **Snap:** the slots get less deep towards the hollows. That pushes each ear in by 0.8 mm, most at 1 mm from home; there it springs back. This is the only snap: the flats pass the slots with 0.45 mm of room on each side.
- **A flange on the lid** sits in each slit and keeps it from closing: a convex wedge of 45°, 2.0 mm thick, that points at the axis from the rear top corner of the recess. At -45° it lies over a dip of the same shape in the ear, so there the ear can flex. From closed on it faces solid ear, and the ear can move only 0.1 mm.
- **Why the flange matters:** cones and hollows are at 45°, so any pull on the latch also pushes the ears in.
- **Why this shape:** all that the flange covers while the latch goes on must be a dip, and a dip does not block. From there to closed the latch turns 45°, so a wedge of 45° about the axis has then just left its dip, and all of it blocks: 5.1 mm² per ear closed, 6 mm² from 15° on. A wider wedge, or a tip past the axis, adds nothing when closed. It points the way the latch goes on, so its dip needs no extra width.
- **Tried before:** a smaller wedge from the roof (4.1 mm²), and two bars across two grooves (8.3 mm²), dropped as too fiddly.
- **Strain** about 1.5% at most, and about 25 N to flex one ear.
- **The legs carry the whole pull** that keeps the case shut: 21.2 mm² each, about 7 MPa at 100 N on the case. Much of that is bending, because the legs lie in front of the axis; so a thicker body helps most.
- **Axis 3.0 mm above the lid's edge** (`axis_height`), as low as it can go without cheeks on the lid, which would widen the room the latch takes from the box. The cones reach (1.461 + √(3.046² − 1.461²)) / √2 = 2.92 mm below the axis: half the thickness between the flats, and the radius of a cone at its thick end.
- **Body 4.7 mm thick** (`plate`), as thick as passes the lid's lower rear corner while going on at -45°: 4 − 0.25 + (4.391 − axis_height) / √2. The numbers are the hinge radius, the clearance and the depth of the recess behind the axis. Thicker, and the model bevels that corner, out of the 2 mm wall to the sockets.
- **Room taken**, from the front of the box: 8.4 mm in the lid; in the bottom 7 mm at its top edge and 5 mm below that.
- **Axis lower still, with cheeks:** at 0.25 mm a full 8 mm body fits, with a notch for the lid's corner, and both halves lose about 8.3 mm. Not chosen, because of the cheeks.
- These are plain beam formulas with 2000 MPa for printed PETG; not tested.
- The plate is 23 mm long below the axis, for the legs. A thinner ear or longer slit makes it softer.

### Holding the case shut

Model in `latch_catch.py`: the latch with flexing ears, plus teeth and a catch. Output in `case/latch_catch/`: lid, latch and a piece of the bottom half. Not printed.

![Teeth and catch](case/latch_catch/catch.png)

- **Teeth carry the pull.** One on each side of the recess, 2 mm deep with faces at 45°, in a notch in the latch's side edge. The faces curve about the axis, so a pull does not swing the latch open. Tips and notches have a radius of 0.5 mm.
- **They also pull the lid down.** When closed, the undersides of the teeth overlap the notch faces that rest on them by 0.05 mm (`preload`). Over the last third of the way in, 1.6 mm, that stays the same: there the faces are concentric, so the pull does not swing the latch open. Before that it builds up over ramps of 1 in 12, at the front of the tooth and the rear of the notch, from 0.21 mm of room.
- **What the 0.05 mm does:** the cones are at 45°, so the pull first pushes the ears in, and they can give 0.12 mm before the flanges stop them. So it takes out the play with a few N, like a spring. Beyond 0.12 mm it gets much stiffer.
- **The latch's back is flat to the top,** except for the ears and a round strip of 2.5 mm beside each slit (`backing`). The flanges lean on those strips when the ears push against them.
- **A catch keeps the latch from swinging open.** A post on the box sticks through the latch, between two prongs with a ball each, that click into dimples in the post. To open, pull at the bottom edge.
- **Prongs:** 0.8 mm wide, as thick as the latch, fixed at both ends. The ends turn out by 60°, so a prong bows without being stretched. Full thickness all along: thinned from the back, they also twist.
- **Post:** a hexagon from the front; its underside slopes, 51° from upright, to print without support.
- **Ears:** the slits are 19.55 mm deep, level with the bottom of the slits along the prongs, and 2.25 mm wide, with flanges of 1.95 mm. The ears are 7.0 mm wide, not 6.0, and the legs 5.0 mm, not 4.5.
- **The slits bend back towards the middle** near their end, by 30° and as far as they jogged out: both slanted parts are 4 mm long from corner to corner. All bends have a radius of 4 mm on the middle line. Going on, the strain is 0.8% at the lowest bend and 1.5% at the slit's end. That end lies away from the notches: about 5.5 mm of material between them.
- **Width:** 50 mm, not 40. Only the plain area between prongs and ear slits is wider; strain and forces are the same.
- **Length:** 25.5 mm below the axis, with the teeth at 21.25. The middle of post, prongs and slits is at 10.75, halfway up the latch. That leaves 1.5 mm to the underside of the case, plus the bevel, for a fingernail. Tried and dropped: 5 mm longer, which needed a higher bottom half.
- **Calculated** with 3D finite elements, 2000 MPa and friction 0.3, not tested: ears 1.5% strain at the end of the slit while going on, about 16 N per ear; prongs 1.6% at the ball, 1.4% in the corners, about 5 N at the bottom edge to open. The beam formula in the checks says 25 N per ear, because it leaves out that the foot gives.
- **At 100 N on the case** the legs see about 12 MPa and the part between slit and notch about 16. The peak at the notch itself is not known: it came out at 37 to 48 MPa, but right beside the face that was held rigid, which exaggerates it.
- **To tune after printing:** `click`, how far each prong bends (0.25 mm), and `preload` (0.05 mm).

**Still to be decided: chamfers** on the edges of the latch, and of the recess and post around it. The model has none yet, apart from the bevel for a fingernail.

## Next

1. Print the flush hinge's new test pair, `test_bottom.stl` and `test_lid.stl` in `case/hinge_test_flats/`. Look at the slots' ceilings and at the cones' flats that faced down, feel how hard it snaps, and break it the same way as version H.
2. Print the latch's three test pieces, from `case/latch_catch/`, and tune the click.
3. Then print the whole case, from `case/full/`: three of these hinges and one latch. It is built by `full_case.py` ([README](README.md#the-whole-case)).

The commands are in the [README](README.md#hinge).
