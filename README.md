# Ratchet case

3D-printed case for a 1/4" + 3/8" socket set, modelled in [build123d](https://github.com/gumyr/build123d).

This stage is the **negative model**: the voids the tools occupy inside the box. The box itself comes later.

![preview](negative_preview.png)

## Files

- `inventory.py` holds all measurements (mm). Edit measurements here only.
- `parts.py` has one function per tool, each returning that tool's void in its own local frame.
- `layout.py` places the voids, checks spacing, and exports `negative.step` and `negative.stl`.
- `preview.py` renders `negative_preview.png` from the STL.

## Run

Uses [uv](https://docs.astral.sh/uv/); dependencies live in `pyproject.toml` (locked in `uv.lock`).

```
uv sync
uv run layout.py
uv run preview.py
```

`uv sync` also installs the `dev` (mypy) and `preview` (trimesh, matplotlib) groups by default; use `--no-group preview` to skip the latter.

## Type checking

The code is fully annotated and checked with `mypy --strict` (build123d ships type information):

```
uv run mypy
```

## Conventions

- Plan view: the ratchet runs along X at y = 0, head at +X. The 12-point / extension / reducer row and the imperial row are at +Y; the metric row is at -Y. The 12-point / extension / reducer row runs along the shaft on one centre line. The 6-point rows line up on their outer edge (the box wall), leaving room for labels on the inner side. The disc stands on edge past the ratchet head.
- Every void is the tool's own shape at its true height, plus `CLR`.
- z = 0 is the lowest void (the floor): the bottom of the ratchet's stud hole.
- The parting plane between the two halves of the box (`PART_Z`) is the axis of the ratchet shaft. The extension and reducer lie with their axes on it. Sockets and the disc stand so their voids reach `GRAB` (10 mm) above it, but never below the floor.
- The ratchet head's top is level with the top of the shaft; the knob sits on top of it.
- `CLR` (0.5 mm) is added to void diameters and lengths, never below a surface a tool rests on.
- `WALL` (2.0 mm) is the minimum material between voids; `layout.py` reports any pair closer than this.
- Sockets stand drive-end up on pegs: nominal across-flats, height nominal / 2. 12-point pegs are two hexes 30° apart.
- The ratchet shaft, extension, reducer and disc are true cylinders.
