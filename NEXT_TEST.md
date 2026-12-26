# The next test print

One small case that collects what is on trial, so that it all gets tested in one print. This page says what is tested and how, and keeps the results. Every new test gets a number, a row in the table and a section here.

Model in `next_test.py`, output in `case/next_test/`. Not printed yet.

![The next test print](case/next_test/test.png)

| | On trial | Status |
|---|---|---|
| 1 | [The new latch, on a real case with hinges](#1-the-new-latch) | ready to print |

## The piece

- A small, solid case of 66 × 40 × 43 mm with two hinges and one latch, the one of [`hinge_latch_test.py`](HINGE.md#test-print-of-hinge-and-latch-together). It follows [the 2 × 6 case](GRID_LAYOUT.md#the-case-in-3d): when that changes, this does too.
- Only what is on trial differs from that case, and it is set in `next_test.py`.
- **Print** all three parts as they are in the files, without support: the bottom upright, the lid upside down, the latch on its front and in PETG. `latch.stl` is the same as the one in `case/latch_test/`. Bottom and lid of that test do not fit here.
- **Put together:** the latch on the loose lid first, swung inward by 45°. Then the lid on the bottom, opened to 55°, with both hinges in line with their slots.

## 1. The new latch

What changed and why is in [HINGE.md](HINGE.md#test-print-of-the-latch-alone). In short: straight ear slits, a longer nose that sticks out 0.3 mm, balls that click in 0.4 mm deep, a bevel that springs the latch open, and teeth with some room in their notches. That test holds the lid with pegs. Here it is held by hinges, with the air and the shadow line between the halves, as in the real case.

| Question | How to test | Expected from the model | Result |
|---|---|---|---|
| Does it lock when fully closed? | Close it, then shake the case and pull lightly at the latch | About 6 N at the lower edge to open it | |
| Does it spring open? | Pull at the scallop, slowly | By itself from 2.5 mm before the end of the click | |
| Do the teeth find their notches with the lid on hinges? | Close the lid without lining it up by hand | 0.45 mm of room below the teeth where they go in, 0.2 mm when closed | |
| Does the lid rattle, now that the teeth do not pull it down? | Shake it closed; try to lift the lid's front | About 0.1 mm of play until the balls hold it back, 0.2 mm until the teeth stop it | |
| Do prongs and arms last? | Click it 50 times. Look for white marks on the outer side of the prongs, behind the balls, and on the arms at the V notches | 1.3% stretch in the prongs, about 1.5% strain in the arms | |

**If it is good,** its settings move from `latch_test.py` to the defaults in `latch_catch.py`, and the cases are rebuilt with it. The case that is 24 mm high under the lid is too low for it: the latch would stick out 2.5 mm below.

## Also in this print

Not on trial here, but it comes along with the case, so worth a look:

- **Hinges:** does the lid click on at 55° and stop at 105°? The real case has a third one, so there the lid takes about half as much force again to go on.
- **Air and shadow line:** do the halves only touch at the pads beside the latch? They are shorter here than in the real case, because the piece is only 66 mm long.

## Adding a test

1. Set what is on trial in `NextTest`, in `next_test.py`. Give the piece more `length` or `depth` if it needs room.
2. Add checks for it in `main`, and a line to the list at the top of the script.
3. Add a row to the table above, and a section with questions, how to test them and what the model expects.
