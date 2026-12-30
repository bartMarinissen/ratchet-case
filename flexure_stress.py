"""Strain in the fingers of flexure.py while a socket pushes them out, by finite elements.

  uv run --all-groups flexure_stress.py               calculate, check, and draw case/grid/strain.png
  uv run --all-groups flexure_stress.py fillet=0.4    the same numbers for another finger, without the picture

The side view as a plane, as thick as the finger is wide: the finger with its fillets, and the case around its root. Linear, with
triangles whose sides have a node in the middle. The socket is a force on the point that sticks out most, so
the stress right there means nothing; peaks leave out 1 mm around it. Once the tip meets the back of the slot it
stays there, but can slide up and down: a second force, on the point that gets there first.
"""
import sys
from collections.abc import Callable
from concurrent.futures import ThreadPoolExecutor
from dataclasses import dataclass, replace
from functools import cached_property
from pathlib import Path
from typing import Any

import matplotlib.pyplot as plt
import numpy as np
import shapely
from manifold3d import CrossSection
from matplotlib.axes import Axes
from matplotlib.cm import ScalarMappable
from matplotlib.colors import LinearSegmentedColormap, Normalize
from matplotlib.path import Path as MplPath
from matplotlib.tri import Triangulation
from scipy.sparse import coo_matrix
from scipy.sparse.linalg import splu
from scipy.spatial import Delaunay
from shapely.geometry import MultiPoint, Polygon

from flexure import LIMIT, Finger, FlexCase, Seat
from full_case_draw import BOX, INK
from grid_case import OUT, GridCase
from hinge_flats import Check, show
from hinge_shapes import outline
from latch_flex import MODULUS

POISSON = 0.38
Size = Callable[[np.ndarray], np.ndarray]


# ---------------------------------------------------------------- mesh
def spaced(p: np.ndarray, size: Size) -> np.ndarray:
    """A closed outline with new points, about size apart. Corners stay."""
    a, b = p - np.roll(p, 1, 0), np.roll(p, -1, 0) - p
    bend = np.abs(np.arctan2(a[:, 0] * b[:, 1] - a[:, 1] * b[:, 0], (a * b).sum(1)))
    corners = np.flatnonzero(bend > np.radians(20))
    p = np.roll(p, -corners[0], 0)
    corners = np.append(corners - corners[0], len(p))
    p = np.vstack([p, p[:1]])
    out = []
    for i, j in zip(corners, corners[1:]):
        run = p[i:j + 1]
        long = np.r_[0, np.cumsum(np.linalg.norm(np.diff(run, axis=0), axis=1))]
        fine = np.linspace(0, long[-1], max(3, int(long[-1] / 0.02)))
        at = np.column_stack([np.interp(fine, long, run[:, k]) for k in (0, 1)])
        per = 1 / size(at)
        count = np.r_[0, np.cumsum((per[1:] + per[:-1]) / 2 * np.diff(fine))]
        n = max(1, int(np.ceil(count[-1])))
        where = np.interp(np.linspace(0, count[-1], n + 1)[:-1], count, fine)
        out.append(np.column_stack([np.interp(where, long, run[:, k]) for k in (0, 1)]))
    return np.vstack(out)


def triangles(edge: np.ndarray, size: Size) -> tuple[np.ndarray, np.ndarray]:
    """Points and triangles inside this outline."""
    inside, inner = Polygon(edge), np.empty((0, 2))
    shapely.prepare(inside)

    def connect() -> tuple[np.ndarray, np.ndarray]:
        """Splits pieces of the outline until they all are sides of triangles."""
        nonlocal edge
        while True:
            points, n = np.vstack([edge, inner]), len(edge)
            t = np.asarray(Delaunay(points).simplices)
            sides = np.sort(t[:, [[0, 1], [1, 2], [2, 0]]].reshape(-1, 2), axis=1)
            after = np.roll(np.arange(n), -1)
            own = np.sort(np.column_stack([np.arange(n), after]), axis=1)
            lost = np.flatnonzero(~np.isin(own @ [len(points), 1], sides @ [len(points), 1]))
            if not len(lost):
                middle = points[t].mean(1)
                t = t[shapely.contains_xy(inside, middle[:, 0], middle[:, 1])]
                return points, t[area(points, t) > 1e-9]
            edge = np.insert(edge, lost + 1, (edge[lost] + edge[after[lost]]) / 2, axis=0)
    for _ in range(14):
        points, t = connect()
        middle = points[t].mean(1)
        big = np.sqrt(2.31 * area(points, t)) > 1.25 * size(middle)
        if not big.any():
            break
        inner = np.vstack([inner, middle[big]])
    for _ in range(8):      # each point to the middle of its neighbours
        points, t = connect()
        i, j = t[:, [0, 1, 2, 1, 2, 0]].ravel(), t[:, [1, 2, 0, 0, 1, 2]].ravel()
        count = np.maximum(np.bincount(i, minlength=len(points)), 1)
        inner = np.column_stack([np.bincount(i, points[j, k], len(points)) / count for k in (0, 1)])[len(edge):]
    points, t = connect()
    assert abs(area(points, t).sum() - inside.area) < 1e-6 * inside.area, "the mesh does not follow the outline"
    return points, t


def area(p: np.ndarray, t: np.ndarray) -> np.ndarray:
    a, b, c = (p[t[:, k]] for k in range(3))
    return np.asarray(np.abs((b[:, 0] - a[:, 0]) * (c[:, 1] - a[:, 1]) - (b[:, 1] - a[:, 1]) * (c[:, 0] - a[:, 0])) / 2)


# ---------------------------------------------------------------- finite elements
@dataclass(frozen=True)
class Bent:
    """The finger with its contact pushed out this far."""
    points: np.ndarray
    triangles: np.ndarray
    contact: np.ndarray
    tip: np.ndarray | None  # where it is held, if it is
    force: float            # N, of the socket
    moved: np.ndarray       # mm, of each point
    stress: np.ndarray      # MPa, of each point: x, y and shear

    @cached_property
    def most(self) -> np.ndarray:
        """Largest principal stress: pulls if positive."""
        x, y, xy = self.stress.T
        return np.asarray((x + y) / 2 + np.hypot((x - y) / 2, xy))

    @cached_property
    def least(self) -> np.ndarray:
        """And the smallest: presses if negative."""
        x, y, _ = self.stress.T
        return np.asarray(x + y - self.most)

    @cached_property
    def away(self) -> np.ndarray:
        at = [self.contact] if self.tip is None else [self.contact, self.tip]
        return np.asarray(np.min([np.linalg.norm(self.points - p, axis=1) for p in at], axis=0) > 1.0)

    @cached_property
    def size(self) -> np.ndarray:
        """Largest strain in %, without its sign."""
        return np.asarray(100 / MODULUS * np.maximum(np.abs(self.most - POISSON * self.least), np.abs(self.least - POISSON * self.most)))

    def peak(self, pulled: bool) -> tuple[float, float, float]:
        """Stress, strain and height where it pulls or presses most."""
        here, other = (self.most, self.least) if pulled else (-self.least, -self.most)
        k = int(np.where(self.away, here, -np.inf).argmax())
        return float(here[k]), float((here[k] - POISSON * other[k]) / MODULUS), float(self.points[k, 1])

    @property
    def strain(self) -> float:
        return max(self.peak(True)[1], self.peak(False)[1])


@dataclass(frozen=True)
class Solved:
    """Two cases, each with the contact pushed out 1 mm: free, and with the tip held. Everything is in proportion to that."""
    free: Bent
    held: Bent | None
    touch: float            # mm of push at which the tip meets the slot's back

    def at(self, push: float) -> Bent:
        f, h = self.free, self.held
        first = min(push, self.touch)
        if h is None or push <= first:
            return replace(f, force=push * f.force, moved=push * f.moved, stress=push * f.stress)
        then = push - first
        return replace(h, force=first * f.force + then * h.force, moved=first * f.moved + then * h.moved, stress=first * f.stress + then * h.stress)


def solve(points: np.ndarray, t: np.ndarray, thick: float, fixed: Callable[[np.ndarray], np.ndarray], contact: tuple[float, float],
          to_back: Callable[[np.ndarray], np.ndarray] | None = None) -> Solved:
    """fixed says which points do not move; a force in x pushes the one nearest to contact. to_back is how far
    points are in front of the slot's back; the first one above the contact that gets there is held."""
    sides = np.sort(t[:, [[0, 1], [1, 2], [2, 0]]].reshape(-1, 2), axis=1)
    pairs, which = np.unique(sides, axis=0, return_inverse=True)
    nodes = np.vstack([points, points[pairs].mean(1)])
    parts = np.hstack([t, len(points) + which.reshape(-1, 3)])

    p = points[t]
    twice = (p[:, 1, 0] - p[:, 0, 0]) * (p[:, 2, 1] - p[:, 0, 1]) - (p[:, 1, 1] - p[:, 0, 1]) * (p[:, 2, 0] - p[:, 0, 0])
    nxt, prv = p[:, [1, 2, 0]], p[:, [2, 0, 1]]
    slope = np.stack([nxt[..., 1] - prv[..., 1], prv[..., 0] - nxt[..., 0]], -1) / twice[:, None, None]    # of the corners' weights
    elastic = MODULUS / (1 - POISSON ** 2) * np.array([[1, POISSON, 0], [POISSON, 1, 0], [0, 0, (1 - POISSON) / 2]])
    strains = []
    for k in range(3):      # the points where stress is most exact, one near each corner
        w = np.full(3, 1 / 6)
        w[k] = 2 / 3
        d = np.concatenate([(4 * w - 1)[None, :, None] * slope,
                            np.stack([4 * (w[i] * slope[:, j] + w[j] * slope[:, i]) for i, j in ((0, 1), (1, 2), (2, 0))], 1)], 1)
        b = np.zeros((len(t), 3, 12))
        b[:, 0, 0::2] = b[:, 2, 1::2] = d[..., 0]
        b[:, 1, 1::2] = b[:, 2, 0::2] = d[..., 1]
        strains.append(b)
    each = sum(np.einsum("eki,kl,elj,e->eij", b, elastic, b, np.abs(twice) / 6 * thick) for b in strains)
    dofs = np.stack([2 * parts, 2 * parts + 1], -1).reshape(len(t), 12)
    n = 2 * len(nodes)
    stiff = coo_matrix((np.asarray(each).ravel(), (np.repeat(dofs, 12, 1).ravel(), np.tile(dofs, (1, 12)).ravel())), shape=(n, n)).tocsc()
    free = np.flatnonzero(~np.repeat(fixed(nodes), 2))
    solver = splu(stiff[free][:, free])
    weight = np.repeat(np.abs(twice), 3)
    total = np.bincount(t.ravel(), weight, len(points))

    def pushed(at: int) -> np.ndarray:
        """How everything moves with 1 N in x on this point."""
        load, u = np.zeros(n), np.zeros(n)
        load[2 * at] = 1
        u[free] = solver.solve(load[free])
        return u

    def bent(u: np.ndarray, force: float, tip: np.ndarray | None) -> Bent:
        s = np.stack([np.einsum("kl,elj,ej->ek", elastic, b, u[dofs]) for b in strains], 1)
        s = 2 * s - s.sum(1, keepdims=True) / 3         # out to the corners
        stress = np.column_stack([np.bincount(t.ravel(), weight * s[..., k].ravel(), len(points)) / total for k in range(3)])
        return Bent(points, t, points[at], tip, force, u.reshape(-1, 2)[:len(points)], stress)
    at = int(np.linalg.norm(points - contact, axis=1).argmin())
    one = pushed(at)
    loose = bent(one / one[2 * at], 1 / float(one[2 * at]), None)
    if to_back is None:
        return Solved(loose, None, np.inf)
    reach = np.where(points[:, 1] > contact[1], to_back(points) / np.maximum(loose.moved[:, 0], 1e-9), np.inf)
    tip = int(reach.argmin())
    other = pushed(tip)
    both = one - other * one[2 * tip] / other[2 * tip]
    return Solved(loose, bent(both / both[2 * at], 1 / float(both[2 * at]), points[tip]), float(reach[tip]))


# ---------------------------------------------------------------- the finger
def drawn(c: FlexCase, s: Seat) -> tuple[CrossSection, CrossSection]:
    """The slot and its finger, with all points of their curves."""
    return c.room(s), c.tilted(c.finger.shape, s.tilt).translate((s.out, 0))


def around(c: FlexCase, s: Seat, top: float | None = None) -> CrossSection:
    """The case beside the finger, up to its own face, or cut off at this height."""
    low, high = -c.latch.bottom_height - s.up, -s.up
    floor, rim = (s.floor, high) if top is None else (top, top)
    block: list[tuple[float, float]] = [(-6, low), (6, low), (6, rim), (0, rim), (0, floor), (-6, floor)]
    if top is not None:
        block = [(-6, low), (6, low), (6, top), (-6, top)]
    return outline(block) - drawn(c, s)[0]


def finger(c: FlexCase, s: Seat, fine: float = 1.0) -> Solved:
    """Smaller triangles with a smaller fine."""
    top = s.floor - 1
    shape = drawn(c, s)[1]
    whole = (around(c, s, top) + shape).offset(0.002, quality=16).offset(-0.002, quality=16).simplify(0.001)
    edge = max(whole.to_polygons(), key=len)
    flex = Polygon(max(shape.to_polygons(), key=len))
    low = np.array(flex.exterior.coords)
    roots = MultiPoint(low[low[:, 1] < c.finger.root + c.finger.fillet + 0.3])

    def size(p: np.ndarray) -> np.ndarray:
        q = shapely.points(p)
        return np.asarray(fine * np.minimum(0.15 + 0.25 * shapely.distance(q, flex), c.finger.fillet / 12 + 0.15 * shapely.distance(q, roots)))

    def fixed(p: np.ndarray) -> np.ndarray:
        """Where the case goes on; its underside is free."""
        cut = (np.abs(p[:, 1] - top) < 1e-3) & (shapely.distance(shapely.points(p), flex) > c.finger.gap / 2)
        return np.asarray((np.abs(p[:, 0]) > 6 - 1e-3) | cut)
    points, t = triangles(spaced(edge, size), size)
    high = points[points[:, 1] > 3]
    return solve(points, t, s.width, fixed, tuple(high[high[:, 0].argmin()]), lambda p: c.to_back(p, s.tilt))


def room_behind(c: FlexCase, s: Seat, b: Bent) -> float:
    """Between finger and slot, from above the fillets up to the contact."""
    shape = Polygon(max(drawn(c, s)[1].to_polygons(), key=len)).buffer(0.01)
    here = (b.points[:, 1] > c.finger.root + c.finger.fillet + 0.2) & (b.points[:, 1] < b.contact[1]) & shapely.contains_xy(shape, b.points)
    return float(c.to_back((b.points + b.moved)[here], s.tilt).min())


def plain_beam() -> tuple[float, float]:
    """Force and stress of a straight beam, as a part of what the textbook says."""
    long, t, w = 20.0, 1.5, 4.0
    size: Size = lambda p: np.full(len(p), 0.15)
    points, tri = triangles(spaced(np.array([(0.0, 0.0), (t, 0.0), (t, long), (0.0, long)]), size), size)
    r = solve(points, tri, w, lambda p: np.asarray(p[:, 1] < 1e-6), (0.0, long)).free
    middle = np.abs(points[:, 1] - long / 2) < 0.3       # away from the ends, where the textbook is exact
    bent = r.force * (long - points[middle, 1]) * 6 / (w * t ** 2) * (1 - 2 * points[middle, 0] / t)
    k = int(np.abs(bent).argmax())
    found = r.most[middle][k] if bent[k] > 0 else r.least[middle][k]
    return r.force / (MODULUS * w * t ** 3 / 4 / long ** 3), float(found / bent[k])


# ---------------------------------------------------------------- output
def pushes(c: FlexCase, s: Seat) -> tuple[float, float]:
    """With a socket stored, and flush with the pocket's wall."""
    return c.push - s.out, -c.finger.contact[0] - s.out


def check(c: FlexCase, seats: dict[str, Seat]) -> tuple[list[Check], dict[str, Solved]]:
    with ThreadPoolExecutor(3) as pool:
        beam = pool.submit(plain_beam)
        finer = {k: pool.submit(finger, c, s, 0.45) for k, s in seats.items()}
        normal = {k: pool.submit(finger, c, s, 0.8) for k, s in seats.items()}
        solved, better = {k: f.result() for k, f in normal.items()}, {k: f.result() for k, f in finer.items()}
        force, stress = beam.result()
    off = max(abs(a / b - 1) for k, s in seats.items() for push in pushes(c, s) for rough, fine in ((solved[k].at(push), better[k].at(push)),)
              for a, b in ((rough.force, fine.force), *((rough.peak(p)[0], fine.peak(p)[0]) for p in (True, False))))
    out = [Check("a plain beam is as in the textbook", max(abs(force - 1), abs(stress - 1)) < 0.02, f"force {force:.3f} and stress {stress:.3f} times that"),
           Check("smaller triangles give the same", off < 0.05, f"{100 * off:.1f} % apart at most, {len(better[next(iter(seats))].free.triangles)} triangles")]
    for name, r in better.items():
        # The tip moves further than the contact, so with less room behind it, it needs less than that less push.
        meant, flush = c.finger.stop - seats[name].out / float(c.finger.sway(np.array([c.finger.tip]))[0]), pushes(c, seats[name])[1]
        out.append(Check(f"{name}: the tip meets the slot's back when it should", abs(r.touch - meant) < 0.03 and r.touch < flush,
                         f"at {r.touch:.2f} mm of push, meant {meant:.2f}, flush at {flush:.2f}"))
        for push in pushes(c, seats[name]):
            b = r.at(push)
            (pull, pull_strain, at), (press, press_strain, low) = b.peak(True), b.peak(False)
            out.append(Check(f"{name}, pushed {push:.2f} mm", b.strain < LIMIT,
                             f"{b.force:.2f} N; pulls {pull:.1f} MPa, {100 * pull_strain:.2f} %, at {at:.1f} mm; "
                             f"presses {press:.1f} MPa, {100 * press_strain:.2f} %, at {low:.1f} mm"))
        left = room_behind(c, seats[name], r.at(pushes(c, seats[name])[-1]))
        out.append(Check(f"{name}: room behind the finger below its contact, flush with the wall", left > 0.03, f"{left:.2f} mm"))
    return out, better


def picture(c: FlexCase, seats: dict[str, Seat], solved: dict[str, Solved], path: Path) -> None:
    colors = LinearSegmentedColormap.from_list("strain", ["#f3f8fe", "#b4d3f7", "#5fa3ec", "#257de0", "#1757ac", "#071f47"], 256).with_extremes(over="#f08c3e")
    top = float(np.ceil(1000 * max(r.at(pushes(c, seats[n])[1]).strain for n, r in solved.items()))) / 10
    scale = Normalize(0, top)
    fig = plt.figure(figsize=(17, 16))
    grid = fig.add_gridspec(3, 4, height_ratios=(30.6, 9.4, 0.5), hspace=0.1, wspace=0.06)

    def panel(ax: Axes, s: Seat, r: Bent, view: tuple[float, float, float, float], case_too: bool) -> None:
        """Strain in the finger, or also in the case."""
        shape = Polygon(max(drawn(c, s)[1].to_polygons(), key=len))
        case = shapely.union_all([Polygon(p) for p in around(c, s).to_polygons()])
        dense = np.array(shape.segmentize(0.1).exterior.coords)
        near = np.linalg.norm(r.points[None] - dense[:, None], axis=2)
        three = np.argsort(near, 1)[:, :3]
        w = 1 / (np.take_along_axis(near, three, 1) + 1e-6)
        moved = dense + np.einsum("nk,nki->ni", w / w.sum(1, keepdims=True), r.moved[three])

        def line(rest: np.ndarray, now: np.ndarray, other: Polygon) -> None:
            """Not where finger and case are one."""
            joined = shapely.distance(shapely.points(rest), other) < 0.01
            ax.plot(*np.where(joined[:, None], np.nan, now).T, color=INK, lw=1.2, zorder=4)
        for part in shapely.get_parts(case):
            edge = np.array(part.segmentize(0.05).exterior.coords)
            ax.fill(*edge.T, fc=BOX, lw=0)
            line(edge, edge, shape)
        line(dense, moved, case)
        x, y = (r.points + r.moved).T
        now = Triangulation(x, y, r.triangles)
        for drawing in (ax.tricontourf(now, r.size, levels=np.linspace(0, top, 121), cmap=colors, norm=scale, extend="max"),
                        ax.tricontour(now, r.size, levels=np.arange(0.1, top - 0.01, 0.1), colors="white", linewidths=0.8, alpha=0.7)):
            if not case_too:
                drawing.set_clip_path(MplPath(moved), ax.transData)
        ax.plot([0, 0], [s.floor, -s.up], color="#c0392b", lw=2, ls=":", zorder=5)
        ax.set(xlim=view[:2], ylim=view[2:], aspect="equal", xticks=[], yticks=[])
        ax.spines[:].set_color("#c9ccd3")
    for k, (name, s, push) in enumerate((n, s, p) for n, s in seats.items() for p in pushes(c, s)):
        r = solved[name].at(push)
        ax = fig.add_subplot(grid[0, k])
        panel(ax, s, r, (-4.6, 4.2, -17.2, 13.4), False)
        x, y = r.contact + r.moved[np.linalg.norm(r.points - r.contact, axis=1).argmin()]
        ax.annotate("", (x, y), (x - 1.6, y), arrowprops={"arrowstyle": "-|>", "color": INK, "lw": 2.2, "shrinkA": 0, "shrinkB": 0})
        ax.text(-4.3, y + 1, f"{r.force:.2f} N", fontsize=17, weight="bold", color=INK)
        ax.set_title(f"{name}\npushed {push:.2f} mm", fontsize=15, color=INK)
        ax = fig.add_subplot(grid[1, k])
        middle = float(np.mean([p[0] for p in max(drawn(c, s)[1].to_polygons(), key=len) if p[1] < c.finger.root + 0.2]))
        panel(ax, s, r, (middle - 2.7, middle + 2.7, c.finger.root - 1.1, c.finger.root + 4.66), True)
        ax.set_title(f"root; most: {100 * r.strain:.2f} %", fontsize=13, color=INK)
    bar = fig.colorbar(ScalarMappable(scale, colors), cax=fig.add_subplot(grid[2, 1:3]), orientation="horizontal")
    bar.set_label("Strain in %, a white line at each 0.1. Movement at its true size. Dotted: the pocket's wall.", fontsize=13)
    fig.savefig(path, dpi=80, bbox_inches="tight")
    plt.close(fig)


def main() -> None:
    settings: dict[str, Any] = {}
    for arg in sys.argv[1:]:
        name, _, value = arg.partition("=")
        if name not in ("root", "gap", "stop", "fillet"):
            raise SystemExit(f"unknown setting {name!r}; there are: root, gap, stop, fillet")
        settings[name] = float(value)
    c = GridCase(finger=replace(Finger(), **settings))
    seats = {"smallest pockets": min((s for s in c.seats.values() if not s.tilt), key=lambda s: s.width)}
    seats |= {name.replace("mm socket", " mm pocket"): s for name, s in c.seats.items() if s.tilt}
    checks, solved = check(c, seats)
    if not settings:
        OUT.mkdir(parents=True, exist_ok=True)
        picture(c, seats, solved, OUT / "strain.png")
    if not show(checks):
        raise SystemExit("some checks failed")


if __name__ == "__main__":
    main()
