"""Nine test hinges on one plate: three ear thicknesses times three snap sizes.

The first of each is the current C-ear design in hinge_c_ears.py; the others are only
stiffer. Marks are sunk into the front face of both parts:
  round dots   ear thickness (1, 2, 3 = EARS)
  square dots  snap size     (1, 2, 3 = BITES)
Every lid has room for the thickest ear, so all parts can be combined.
"""
import contextlib
import io
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import trimesh
from manifold3d import Manifold

import hinge_c_ears as hf

EARS = [3.5, 4.5, 5.5]
BITES = [0.2, 0.25, 0.3]
DOT, PITCH, SUNK = 1.7, 2.6, 0.6


def marks(count: int, x: float, z: float, square: bool) -> Manifold:
    y = -hf.ROOM_R - 3.0        # front face of the test blocks
    out = Manifold()
    for i in range(count):
        c = x + (i - (count - 1) / 2) * PITCH
        if square:
            out += hf.box(c - DOT / 2, c + DOT / 2, y - 1, y + SUNK, z - DOT / 2, z + DOT / 2)
        else:
            out += Manifold.cylinder(1 + SUNK, DOT / 2, DOT / 2, 48).rotate((-90, 0, 0)).translate((c, y - 1, z))
    return out


def variant(e: int, b: int) -> tuple[Manifold, Manifold]:
    hf.EAR, hf.BITE = EARS[e], BITES[b]
    hf.X1, hf.LID_X = hf.X0 + EARS[e], hf.X0 + max(EARS)
    bottom, lid = hf.test_piece()
    x = hf.LID_X / 2 + 1
    for_both = [(e + 1, -x, False), (b + 1, x, True)]
    for n, at, square in for_both:
        bottom -= marks(n, at, -3.4, square)
        lid -= marks(n, at, 3.8, square)
    return bottom, lid


def checked(eb: tuple[int, int]) -> tuple[bool, str]:
    text = io.StringIO()
    with contextlib.redirect_stdout(text):
        ok = hf.report(*variant(*eb))
    return ok, text.getvalue()


def main() -> None:
    grid = [(e, b) for e in range(3) for b in range(3)]
    with ProcessPoolExecutor(5) as pool:
        results = list(pool.map(checked, grid))
    for (e, b), (ok, text) in zip(grid, results):
        opens = next(line for line in text.splitlines() if "snaps in" in line).split(": ", 1)[1]
        print(f"{'ok  ' if ok else 'FAIL'} ear {EARS[e]} ({e + 1} round), snap {BITES[b]} ({b + 1} square): {opens}")
        if not ok:
            print(text)

    out = Path(__file__).parent / "case" / "hinge_test_flats" / "variants"
    out.mkdir(parents=True, exist_ok=True)
    plate = []
    for e, b in grid:
        bottom, lid = variant(e, b)
        for k, m in enumerate((bottom, lid.rotate((180, 0, 0)))):
            x0, y0, z0, x1, y1, _ = m.bounding_box()
            m = m.translate((-(x0 + x1) / 2 + b * 30, -(y0 + y1) / 2 - (2 * e + k) * 18, -z0))
            mesh = m.to_mesh()
            plate.append(trimesh.Trimesh(mesh.vert_properties[:, :3], mesh.tri_verts, process=False))
    whole = trimesh.util.concatenate(plate)
    whole.export(out / "all_variants.stl")
    print(f"all_variants.stl: {len(plate)} parts, {whole.extents.round(0)} mm, {whole.volume / 1000:.0f} cm3")
    if not all(ok for ok, _ in results):
        raise SystemExit("some checks failed")


if __name__ == "__main__":
    main()
