"""How far the outside edges of the case can be rounded, and what limits them.

  uv run --all-groups full_case_rounding.py

Compared with a case with sharp edges, rounding may not make a half's thinnest wall any
thinner, come closer to a label than Case.label_gap or to what is in Case.thin, or take anything off the latch's teeth or
the room for the hinges.
"""
from collections.abc import Callable
from concurrent.futures import ThreadPoolExecutor

import numpy as np
from manifold3d import Manifold

from full_case import Case
from hinge_shapes import box

Limit = tuple[str, Callable[[Manifold], bool]]


def around(m: Manifold) -> Manifold:
    """What is outside a half; its parting plane does not count."""
    x0, y0, z0, x1, y1, z1 = m.bounding_box()
    low, high = (z0 - 5, z1) if z1 < 1 else (z0, z1 + 5)
    return box(x0 - 5, x1 + 5, y0 - 5, y1 + 5, low, high) - m


def limits(c: Case, up: int) -> list[Limit]:
    """Tests that a half has to pass, each with its name."""
    cut = {"finger cutout": c.finger_cut}
    voids = c.lid_voids if up > 0 else {t.name: t.void for t in c.tools} | cut
    voids = {k: v.trim_by_plane((0, 0, up), 0) for k, v in voids.items()}
    sharp = around(c.slab(up, 0.0, 0.05))
    least = min(v.min_gap(sharp, 6.0) for v in voids.values()) - 0.003
    print(f"{'lid' if up > 0 else 'bottom'}: thinnest wall to the outside, sharp edges: {least + 0.003:.2f} mm")

    def wall(v: Manifold) -> Callable[[Manifold], bool]:
        return lambda m: bool(v.min_gap(around(m), 6.0) >= least)

    def inside(v: Manifold) -> Callable[[Manifold], bool]:
        return lambda m: bool((v - m).volume() < 1e-3)
    out: list[Limit] = [(k, wall(v)) for k, v in voids.items()]
    h, l = c.hinge, c.latch
    # The ears are flush with the rear wall, and so is the lid beside them.
    room = box(-h.x_end - h.end_gap, h.x_end + h.end_gap, h.radius - 0.5, h.radius, 0, h.radius) if up > 0 else \
        box(-h.x_end - h.end_gap, h.x_end + h.end_gap, h.radius - 0.5, h.radius, -h.foot, 0)
    out += [("hinge", inside(c.from_hinge(room, x))) for x in c.hinge_xs]
    if up < 0:
        w = l.width / 2
        teeth = l.teeth(0) ^ box(-w, w, -l.snap.radius + 0.001, l.wall, l.under, -l.axis_height)
        out.append(("teeth of the latch", inside(c.from_latch(teeth))))
        labels = c.labels.trim_by_plane((0, 0, -1), 0)
        out.append(("labels", lambda m: bool(labels.min_gap(around(m), 3.0) >= c.label_gap)))

        def clear(v: Manifold, gap: float) -> Callable[[Manifold], bool]:
            return lambda m: bool(v.min_gap(around(m), 6.0) >= gap - 0.003)
        out += [(name, clear(v, gap)) for name, v, gap in c.thin]
    return out


def largest(tests: list[Limit], shape: Callable[[float], Manifold], most: float) -> list[tuple[float, str]]:
    """The largest radius each test allows, the strictest first; those that allow all are left out."""
    def one(test: Limit) -> tuple[float, str] | None:
        name, ok = test
        lo, hi = 0.05, most
        if ok(shape(hi)):
            return None
        while hi - lo > 0.01:
            mid = (lo + hi) / 2
            lo, hi = (mid, hi) if ok(shape(mid)) else (lo, mid)
        return lo, name
    with ThreadPoolExecutor(4) as pool:
        return sorted(found for found in pool.map(one, tests) if found)


def study(c: Case) -> None:
    halves = {"bottom": (-1, limits(c, -1)), "lid": (1, limits(c, 1))}

    def report(what: str, found: list[tuple[float, str]]) -> None:
        print(f"{what}: " + ", ".join(f"{r:.2f} {name}" for r, name in found[:6]))
    corner = sorted(one for up, tests in halves.values()
                    for one in largest(tests, lambda r, up=up: c.slab(up, 0.0, r), 14.0))     # type: ignore[misc]
    report("upright edges", corner)
    for name, (up, tests) in halves.items():
        report(f"{name}, with these", largest(tests, lambda r, up=up: c.slab(up, r, corner[0][0]), 13.0))   # type: ignore[misc]
        # Across the corners, with the edges as they are set.
        edge = c.round_lid if up > 0 else c.round_bottom
        most = 0.99 * (c.latch.lid_height if up > 0 else c.latch.bottom_height) / float(np.sin(np.radians(c.bed_overhang)))
        report(f"{name}, across the corners (at most {most:.1f}, the height)",
               largest(tests, lambda r, up=up, edge=edge: c.slab(up, edge, c.corner, r), most))     # type: ignore[misc]


def main() -> None:
    study(Case())


if __name__ == "__main__":
    main()
