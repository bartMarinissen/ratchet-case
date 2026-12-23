"""Several variants of the hinge on one plate, marked with dots.

  uv run hinge_plate.py rim=0.8,0.9,1.0
  uv run hinge_plate.py diameter=7,8 flats_overlap=0.15,0.2,0.25 insertion_angle=20

One or two settings may have several values; the rest hold for every hinge. Marks are
sunk into the front face of both parts, counting along the values as given:
  round dots   the first setting
  square dots  the second setting
Writes plate.stl, and plate.txt with what the dots mean.
"""
import sys
from concurrent.futures import ProcessPoolExecutor
from itertools import product
from typing import Any

import trimesh
from manifold3d import Manifold

from hinge_flats import OUT, Check, Hinge, check, make, read_settings, show
from hinge_shapes import box, mesh

DOT, PITCH, SUNK, SPACE = 1.7, 2.6, 0.6, 6.0


def marks(h: Hinge, count: int, x: float, z: float, square: bool) -> Manifold:
    out = Manifold()
    for i in range(count):
        c = x + (i - (count - 1) / 2) * PITCH
        if square:
            out += box(c - DOT / 2, c + DOT / 2, h.front - 1, h.front + SUNK, z - DOT / 2, z + DOT / 2)
        else:
            out += Manifold.cylinder(1 + SUNK, DOT / 2, DOT / 2, 48).rotate((-90, 0, 0)).translate((c, h.front - 1, z))
    return out


def parts(h: Hinge, rounds: int, squares: int) -> tuple[Manifold, Manifold]:
    """Bottom and lid, marked, as they go on the bed."""
    x = h.x_end / 2 + 1
    bottom, lid = (m - marks(h, rounds, -x, z, False) - marks(h, squares, x, z, True)
                   for m, z in ((h.bottom, -3.4), (h.lid, 3.8)))
    return bottom, lid.rotate((180, 0, 0))


def main() -> None:
    settings = read_settings(sys.argv[1:])
    varied = [name for name, values in settings.items() if len(values) > 1]
    if not 1 <= len(varied) <= 2:
        raise SystemExit("give one or two settings several values, such as rim=0.8,0.9,1.0")
    if most := [name for name in varied if len(settings[name]) > 4]:
        raise SystemExit(f"{most[0]}: at most 4 values, or the dots do not fit")
    first, second = settings[varied[0]], settings[varied[1]] if len(varied) > 1 else [None]
    fixed = {name: values[0] for name, values in settings.items() if name not in varied}

    hinges: dict[tuple[int, int], Hinge] = {}
    for (i, a), (j, b) in product(enumerate(first), enumerate(second)):
        hinges[i, j] = make(fixed | {varied[0]: a} | ({} if b is None else {varied[1]: b}))
    laid = {ij: parts(h, ij[0] + 1, ij[1] + 1 if len(varied) > 1 else 0) for ij, h in hinges.items()}
    sizes = [m.bounding_box() for pair in laid.values() for m in pair]
    dx, dy = (max(s[k + 3] - s[k] for s in sizes) + SPACE for k in (0, 1))
    plate = []
    for (i, j), pair in laid.items():
        for k, m in enumerate(pair):
            x0, y0, z0, x1, y1, _ = m.bounding_box()
            plate.append(mesh(m.translate((i * dx - (x0 + x1) / 2, -(2 * j + k) * dy - (y0 + y1) / 2, -z0))))
    whole: Any = trimesh.util.concatenate(plate)
    OUT.mkdir(parents=True, exist_ok=True)
    whole.export(OUT / "plate.stl")

    key = [f"{shape} dots, {name}: " + ", ".join(f"{n} = {v:g}" for n, v in enumerate(settings[name], 1))
           for shape, name in zip(("round", "square"), varied)]
    key += [f"all: {name} = {v:g}" for name, v in fixed.items()]
    (OUT / "plate.txt").write_text("\n".join(key) + "\n", encoding="utf8")
    print(f"plate.stl: {len(plate)} parts, {whole.extents[0]:.0f} x {whole.extents[1]:.0f} mm", *key, sep="\n")

    with ProcessPoolExecutor(min(5, len(hinges))) as pool:
        results: list[list[Check]] = list(pool.map(check, map(plain, hinges.values())))
    good = True
    for (i, j), checks in zip(hinges, results):
        dots = f"{i + 1} round" + (f", {j + 1} square" if len(varied) > 1 else "")
        print(f"{dots}: {'all checks passed' if all(c.ok for c in checks) else ''}")
        good &= show([c for c in checks if not c.ok])
    if not good:
        raise SystemExit("some checks failed")


def plain(h: Hinge) -> Hinge:
    """A copy without the shapes already made, which cannot go to another process."""
    return Hinge(**{name: getattr(h, name) for name in Hinge.__dataclass_fields__})


if __name__ == "__main__":
    main()
