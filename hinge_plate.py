"""Six test hinges on one plate: three snap sizes times two cone clearances.

Marks are sunk into the front face of both parts:
  square dots  snap size       (1, 2, 3 = BITES)
  round dots   cone clearance  (1, 2 = FITS)
Two square and one round is the design as it stands in hinge_flats.py.
"""
import contextlib
import io
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import trimesh
from manifold3d import Manifold

import hinge_flats as hf
from hinge import box

BITES = [0.15, 0.25, 0.35]
FITS = [0.0, 0.05]
DOT, PITCH, SUNK = 1.7, 2.6, 0.6


def marks(count: int, x: float, z: float, square: bool) -> Manifold:
    y = -hf.ROOM_R - 3.0        # front face of the test blocks
    out = Manifold()
    for i in range(count):
        c = x + (i - (count - 1) / 2) * PITCH
        if square:
            out += box(c - DOT / 2, c + DOT / 2, y - 1, y + SUNK, z - DOT / 2, z + DOT / 2)
        else:
            out += Manifold.cylinder(1 + SUNK, DOT / 2, DOT / 2, 48).rotate((-90, 0, 0)).translate((c, y - 1, z))
    return out


def variant(b: int, f: int) -> tuple[Manifold, Manifold]:
    hf.BITE, hf.FIT = BITES[b], FITS[f]
    bottom, lid = hf.test_piece()
    x = hf.LID_X / 2 + 1
    for count, at, square in ((f + 1, -x, False), (b + 1, x, True)):
        bottom -= marks(count, at, -3.4, square)
        lid -= marks(count, at, 3.8, square)
    return bottom, lid


def checked(bf: tuple[int, int]) -> tuple[bool, str]:
    text = io.StringIO()
    with contextlib.redirect_stdout(text):
        ok = hf.report(*variant(*bf))
    return ok, text.getvalue()


def main() -> None:
    grid = [(b, f) for f in range(len(FITS)) for b in range(len(BITES))]
    with ProcessPoolExecutor(4) as pool:
        results = list(pool.map(checked, grid))
    for (b, f), (ok, text) in zip(grid, results):
        wanted = [line.split(": ", 1)[1] for line in text.splitlines() if "snaps in" in line or "little play" in line]
        print(f"{'ok  ' if ok else 'FAIL'} snap {BITES[b]} ({b + 1} square), clearance {FITS[f]} ({f + 1} round): "
              + "; play ".join(wanted))
        if not ok:
            print(text)

    out = Path(__file__).parent / "case" / "hinge_test_flats"
    out.mkdir(parents=True, exist_ok=True)
    plate, solid = [], 0.0
    for b, f in grid:
        bottom, lid = variant(b, f)
        for k, m in enumerate((bottom, lid.rotate((180, 0, 0)))):
            x0, y0, z0, x1, y1, _ = m.bounding_box()
            mesh = m.translate((-(x0 + x1) / 2 + b * 28, -(y0 + y1) / 2 - (2 * f + k) * 18, -z0)).to_mesh()
            solid += m.volume()
            plate.append(trimesh.Trimesh(mesh.vert_properties[:, :3], mesh.tri_verts, process=False))
    whole = trimesh.util.concatenate(plate)
    whole.export(out / "six_pairs.stl")
    print(f"six_pairs.stl: {len(plate)} parts, {whole.extents.round(0)} mm, {solid / 1000:.0f} cm3")
    if not all(ok for ok, _ in results):
        raise SystemExit("some checks failed")


if __name__ == "__main__":
    main()
