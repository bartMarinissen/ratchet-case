# Ratchet case

3D-printed case for a 1/4" + 3/8" socket set, modelled in [build123d](https://github.com/gumyr/build123d).

![The case](case/full/case.png)

## The whole case

246.9 × 97.2 × 36 mm. `full_case.py` puts the layout, the flush hinge and the latch together, checks the result and writes `case/full/`:

| File | Print it |
|---|---|
| `bottom.stl` | upright, as it is |
| `labels.stl` | together with the bottom, in a second colour: load both as parts of one object, they line up. Leave it out and the labels are engraved 0.6 mm |
| `lid.stl` | upside down, as it is |
| `latch.stl` | on its front, as it is; PETG |

```
uv run --all-groups full_case.py
uv run --all-groups full_case_draw.py       # the pictures, case.png and sections.png
uv run --all-groups full_case_rounding.py   # how far the edges can be rounded, and what limits them
```

- 24 mm below the parting plane and 12 mm above it. That leaves 2.15 mm under the ratchet's stud and 1.85 mm above its knob.
- **The pockets in the lid are wider than the tools.** Sockets stick up to 10 mm out of the bottom, so while the lid turns they would hit the front of a straight pocket. Each pocket is swept along the lid's way: up to about 2.5 mm wider at the front, at the parting plane.
- **Those pockets have a chamfer** of 1.5 mm around their mouths (`lead_in`), for tools that stand a bit off. With the 0.25 mm of room around a tool that catches 1.75 mm. Between neighbours the chamfers run into each other, and 0.5 mm of the lid's face is left where a pocket is 2 mm from the outside. Extender, adapter and the ratchet's shaft have none: lying flat, they are round where they go in.
- The lid has a relief of 0.3 mm over the labels, which stand 0.2 mm proud.
- **Round edges**, as large as they go without thinning anything that matters. Around the underside and the top the arc starts at 60° on the bed, not level with it, so it prints without support.

  | Edge | Radius | Limit |
  |---|---|---|
  | Upright | 8 mm | 8.0: the outer hinges, flush with the rear wall |
  | Underside | 5 mm | 5.2: the latch's teeth (without them 9.1, the 15 mm socket) |
  | Top | 2.9 mm | 2.96: the pockets 2 mm from the side walls. Beyond that, the wall at their top corner gets thinner than the 1.85 mm above the ratchet's knob |

  **Across the corners** these arcs are larger, 13 mm at the underside and 7.5 mm at the top, so the corners are soft like a pillow's. The upright edge is 8 mm where lid and bottom meet and gets rounder from there. It still leans 60° at most. The lid could go to 7.6 mm (the 5/32 socket's pocket) and the underside to 23 (the hinges), but that looks like a boat's hull.

  The latch itself is not rounded, so its lower edge stands up to 0.9 mm proud of the round underside: something to pull on.
- Sizes are those of `Plan`, `Hinge` and `CatchLatch` in their own scripts; the radii are settings of `Case`.
- **Put the lid on while the case is empty.** It goes on at 30°, and 15° forward of straight down: one or two sockets at the back would be in its way.
- Not printed yet, and neither are the test pieces of this latch. The hinge is, and it did well when [broken on purpose](HINGE.md#break-test-the-slot-moved-forward). Print the tests first: [HINGE.md](HINGE.md#next) has the order.

![Sections](case/full/sections.png)

## The negative model

An earlier stage: only the voids of the tools, for a plain rectangular case.

![preview](negative_preview.png)

## Files

- `inventory.py` holds all measurements (mm). Edit measurements here only.
- `parts.py` has one function per tool, each returning that tool's void in its own local frame.
- `layout.py` places the voids, checks spacing, and exports the negative (`negative.step`, `negative.stl`), the label text (`labels.step`, `labels.stl`) and both combined (`negative_labels.stl`).
- `preview.py` renders `negative_preview.png` from the STL.
- `HINGE_LAYOUT.md` describes the layout of the case with hinges and a clasp.
- `full_case.py` builds the whole case, `full_case_draw.py` draws it.
- `grid_layout.py` plans a smaller layout, 2 × 6 gridfinity cells; `grid_case.py` builds the case from it; [GRID_LAYOUT.md](GRID_LAYOUT.md) describes both.
- `flexure.py` has the spring fingers in the pockets of that case, which keep the sockets from rattling; [FLEXURE.md](FLEXURE.md) describes them. `flexure.csv` has their places, and `flexure_stress.py` calculates the stress in them.
- `tests/` has a folder for every numbered test print, with its notes and the files to print. [tests/README.md](tests/README.md) describes the procedure.
- `hinge_layout.py` plans that layout in 2D for any hinge and clasp size, and writes `hinge_layout.png` and `hinge_layout.csv` (positions).

## Run

Uses [uv](https://docs.astral.sh/uv/); dependencies live in `pyproject.toml` (locked in `uv.lock`).

```
uv sync
uv run layout.py
uv run preview.py
```

`uv sync` also installs the `dev` (mypy), `preview` (trimesh, matplotlib) and `case` (hinge scripts) groups by default; use `--no-group preview` to skip one.

## Type checking

The code is fully annotated and checked with `mypy --strict` (build123d ships type information):

```
uv run mypy
```

## Conventions

The plan view and the finger cutout are those of the negative model, `layout.py`; for the case see [HINGE_LAYOUT.md](HINGE_LAYOUT.md).

- Plan view: the ratchet runs along X at y = 0, head at +X. The case is centred on x = 0 and as long as the metric row.
  - Top: imperial 6-points, spread over the full length.
  - Inner row: adapter (stud toward the handle), 12-points, extender (thick end toward the handle), on one centre line.
  - Middle: ratchet, then the disc lying flat past its head, with equal gaps to each other and to both ends.
  - Bottom: metric 6-points, `WALL` apart.
  - The 6-point rows line up on their outer edge (the box wall). Row positions are constants in `layout.py`.
- Every void is the tool's own shape at its true height, plus `CLR`.
- The parting plane between the two halves of the box is the axis of the ratchet shaft, and is z = 0 in the exported files. The extender, adapter and disc are centred on it. Sockets stand so their voids reach `GRAB` (10 mm) above it, but never below the floor (the bottom of the ratchet's stud hole).
- The finger cutout crosses the ratchet shaft and half of the extender. It starts where the extender's thick end stops, and its edges are chamfered.
- The ratchet's shaft void is `SHAFT_EXTRA` (0.5 mm) larger in diameter between the finger cutout and the head.
- Labels are Arial Bold, `TEXT` (4.5 mm), a separate body that sticks out `TEXT_PROUD` (0.2 mm) above the parting plane.
- The ratchet head's top is level with the top of the shaft; the knob sits on top of it.
- `CLR` (0.5 mm) is added to void diameters and lengths, never below a surface a tool rests on.
- `WALL` (2.0 mm) is the minimum material between voids; labels keep `LABEL_GAP` (1.0 mm). `layout.py` reports any pair closer than this.
- Sockets stand drive-end up on pegs: nominal across-flats, height nominal / 2. 12-point pegs are two hexes 30° apart.
- The ratchet shaft, extender, adapter and disc are true cylinders.

## Hinge

A two-part snap hinge for the case. [HINGE.md](HINGE.md) sums up the design and what is still open. The flush hinge is the one to use; all its sizes are settings of `Hinge` in `hinge_flats.py`, in mm and degrees.

```
uv run hinge_flats.py                               # build and check the test pair
uv run hinge_flats.py rim=1.0 insertion_angle=20    # try other settings, saved as custom_*.stl
uv run hinge_plate.py rim=0.8,0.9,1.0               # variants on one plate, marked with dots
uv run hinge_draw.py                                # drawing with sizes
uv run hinge_study.py                               # map of slot angle against insertion angle
uv run hinge_escape.py                              # how well it holds, closed and fully open
uv run hinge_sweep.py                               # slot, insertion and opening angle together
uv run hinge_ideas.py                               # narrower slot, off-centre flats, uneven bevels
uv run hinge_picks.py                               # versions that open to 105 degrees, checked and drawn
```

The second option sticks out behind the case and opens to 180° or more. `axis_out` is how far its axis lies behind the rear wall, in mm.

```
uv run hinge_behind.py                              # build and check the test pair, axis 1 mm out
uv run hinge_behind.py axis_out=0                   # axis in line with the wall: opens to 180 degrees
uv run hinge_behind_draw.py                         # drawings of it
uv run latch.py                                     # how the latch attaches to the lid: test pair
uv run latch_draw.py                                # drawing of it
uv run latch_flex.py                                # latch with flexing ears: test pair
uv run latch_flex_draw.py                           # drawings of it
uv run latch_catch.py                               # the same latch with what holds the case shut: three test pieces
uv run latch_catch_draw.py                          # drawing of it
uv run latch_test.py                                # test print of the 2 x 6 case's latch alone: three parts
uv run latch_test.py draw                           # picture of it
uv run latch_test.py options                        # latches with other prongs, for the same bottom and lid
uv run --all-groups hinge_latch_test.py             # hinge and latch together on a small case: three parts
uv run --all-groups hinge_latch_test.py draw        # picture of it
uv run --all-groups test_1.py                       # test-1: latch, spring fingers and hinge in one print: three parts
uv run --all-groups test_1.py draw                  # pictures of it
uv run --all-groups test_2.py                       # test-2: pockets without plugs: three parts
uv run --all-groups test_2.py draw                  # pictures of it
uv run --all-groups test_3.py                       # test-3: the same with looser fingers and sharper cones in the hinges
uv run --all-groups test_3.py draw                  # pictures of it
```

Output goes to `case/hinge_test_flats/`, `case/hinge_test_behind/`, `case/latch_slot-less/`, `case/latch_flex/`, `case/latch_catch/`, `case/latch_test/`, and `case/hinge_latch_test/`, and that of the numbered tests to `tests/test-1/` and so on. To keep a setting, change its default in `Hinge`.
