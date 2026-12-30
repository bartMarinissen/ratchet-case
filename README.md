# Ratchet case

3D-printed case for a 1/4" + 3/8" socket set, modelled in [build123d](https://github.com/gumyr/build123d).

![The case](case/grid/case.png)

## The case

251.5 × 83.5 × 43 mm: a footprint of 2 × 6 gridfinity cells. `grid_case.py` puts the layout, the flush hinge, the latch and the spring fingers together, checks the result and writes `case/grid/`:

| File | What to do with it |
|---|---|
| `bottom.stl` | print upright, as it is; PETG, 0.4 mm nozzle |
| `lid.stl` | print upside down, as it is |
| `latch.stl` | print on its front, as it is; PETG |
| `labels.svg` | the labels, to laser engrave on the bottom |

```
uv run --all-groups grid_case.py            # build and check
uv run --all-groups grid_case.py draw       # the pictures
uv run --all-groups grid_case.py place      # turn the spring fingers to where they fit, after a change of the layout
uv run --all-groups grid_case.py rounding   # how far the edges can be rounded, and what limits them
```

- [GRID_LAYOUT.md](GRID_LAYOUT.md) describes the layout and the case, and why they are as they are.
- [FLEXURE.md](FLEXURE.md) describes the spring fingers in the pockets, which keep the sockets from rattling.
- [HINGE.md](HINGE.md) describes the hinge and the latch.
- Sizes are settings of `GridPlan`, `GridCase`, `Finger`, `Hinge`, `LongLatch` and `ShadowLine`, in their own scripts.
- **Put the lid on while the case is empty.** It goes on at 30°, and 15° forward of straight down: the 13/32 socket would be in its way.
- Not printed as a whole yet. [HINGE.md](HINGE.md#next) has what was printed so far, and what comes next.

![Sections](case/grid/sections.png)

## The negative model

An earlier stage: only the voids of the tools, for a plain rectangular case.

![preview](negative_preview.png)

## Files

- `inventory.py` holds all measurements (mm). Edit measurements here only.
- `parts.py` has one function per tool, each returning that tool's void in its own local frame.
- `layout.py` places the voids, checks spacing, and exports the negative (`negative.step`, `negative.stl`), the label text (`labels.step`, `labels.stl`) and both combined (`negative_labels.stl`).
- `preview.py` renders `negative_preview.png` from the STL.
- `grid_layout.py` plans the layout of the case in 2D, and writes `grid_layout.png` and `grid_layout.csv` (positions).
- `grid_case.py` builds the case from it. `case_base.py` has what it is made of, and the checks; `case_draw.py` draws it, and `case_rounding.py` finds how far its edges can be rounded.
- `shadow_line.py` has the air between the halves, and the rim and ledge that hide it.
- `flexure.py` has the spring fingers in the pockets, which keep the sockets from rattling; [FLEXURE.md](FLEXURE.md) describes them. `flexure.csv` has their places, and `flexure_stress.py` calculates the stress in them.
- `tests/` has a folder for every numbered test print, with its notes and the files to print. [tests/README.md](tests/README.md) describes the procedure.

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

These are the conventions of the negative model, `layout.py`. The case has the same clearance (`CLR`) and parting plane, but its own arrangement, heights, spacing and labels: see [GRID_LAYOUT.md](GRID_LAYOUT.md).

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
- In the case, sockets stand hex side up on a flat floor. The negative model is older, and still has them drive-end up on pegs: nominal across-flats, height nominal / 2. 12-point pegs are two hexes 30° apart.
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
uv run hinge_one_flat.py                            # study: one flat on each cone, three test pairs
uv run hinge_one_flat_draw.py                       # picture of them next to the current hinge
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
uv run latch_test.py                                # test print of the case's latch alone: three parts
uv run latch_test.py draw                           # picture of it
uv run latch_test.py options                        # latches with other prongs, for the same bottom and lid
uv run --all-groups hinge_latch_test.py             # hinge and latch together on a small case: three parts
uv run --all-groups hinge_latch_test.py draw        # picture of it
```

Output goes to `case/hinge_test_flats/`, `case/hinge_test_one_flat/`, `case/hinge_test_behind/`, `case/latch_slot-less/`, `case/latch_flex/`, `case/latch_catch/`, `case/latch_test/`, and `case/hinge_latch_test/`, and that of the numbered tests to `tests/test-1/` and so on. To keep a setting, change its default in `Hinge`.
