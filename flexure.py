"""Flexures that keep the sockets from rattling: spring fingers in the walls of the pockets, for grid_case.py.

Each finger stands in a slot of its own, is part of the bottom at its lower end, and is printed upright
with it. It sticks out of the pocket's wall and presses on the outside of the socket. FLEXURE.md has the why.

Outlines are drawn from the side: x outward from the pocket's wall, y up from the pocket's floor.
"""
import csv
from collections.abc import Iterator, Sequence
from concurrent.futures import ThreadPoolExecutor
from dataclasses import dataclass
from functools import cached_property
from itertools import combinations
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
from manifold3d import CrossSection, Manifold
from scipy.interpolate import BSpline
from scipy.optimize import Bounds, LinearConstraint, milp
from scipy.sparse import coo_matrix
from shapely import affinity
from shapely.geometry import MultiPolygon, Polygon
from shapely.geometry import box as rect
from shapely.ops import nearest_points

from full_case import Case, union
from full_case_draw import BOX, INK, render
from hinge_flats import Check
from hinge_shapes import box, outline
from latch_flex import MODULUS
from layout import CLR

PLACES = Path(__file__).parent / "flexure.csv"
FINGER = "#f08c3e"
STEP = 5                # degrees between the places that are tried


@dataclass(frozen=True)
class Finger:
    """Settings in mm and degrees."""
    width: float = 4.0
    root: float = -14.5         # the slot's lower end
    gap: float = 0.28           # around the finger
    back: float = 0.5           # but behind and above it: it has to go there
    straight: bool = True       # the slot's back goes straight down from where it reaches furthest, instead of along the finger
    fillet: float = 0.8         # radius, where the finger meets the slot's lower end
    # Control points of one cubic spline: up the side of the socket, over the tip, and down the back.
    spline: tuple[tuple[float, float], ...] = (
        (-2.05, -14.8), (-1.45, -11.0), (-0.90, -7.0), (-0.48, -3.2), (-0.12, -0.3), (-0.21, 2.2), (-0.504, 5.2), (-0.404, 6.3),
        (0.07, 6.85), (0.50, 6.2), (0.50, 4.6), (1.05, 2.0), (1.25, -0.8), (1.20, -4.5), (1.00, -9.0), (0.85, -14.8))

    @cached_property
    def curve(self) -> np.ndarray:
        p, k = np.array(self.spline), 3
        knots = np.r_[[0] * k, np.linspace(0, 1, len(p) - k + 1), [1] * k]
        return np.asarray(BSpline(knots, p, k)(np.linspace(0, 1, 261)))

    @cached_property
    def sides(self) -> tuple[np.ndarray, np.ndarray]:
        """Of the curve, each upwards: next to the socket, and the back."""
        top = int(self.curve[:, 1].argmax())
        return self.curve[:top + 1], self.curve[top:][::-1]

    def across(self, y: float | np.ndarray) -> tuple[np.ndarray, np.ndarray]:
        """x of both sides at this height."""
        a, b = (np.interp(y, np.maximum.accumulate(s[:, 1]), s[:, 0]) for s in self.sides)
        return np.asarray(a), np.asarray(b)

    @cached_property
    def contact(self) -> tuple[float, float]:
        """Where it sticks out most, above the narrow part."""
        s = self.sides[0][self.sides[0][:, 1] > 3]
        x, y = s[s[:, 0].argmin()]
        return float(x), float(y)

    @cached_property
    def body(self) -> CrossSection:
        low = self.root - 1
        return CrossSection([np.vstack([self.curve, [(self.curve[-1, 0], low), (self.curve[0, 0], low)]])[::-1]])

    @cached_property
    def shape(self) -> CrossSection:
        """The finger with its fillets, down to the slot's lower end."""
        foot = CrossSection.square((40, 20)).translate((-20, self.root - 20))
        filled = (self.body + foot).offset(self.fillet, quality=96).offset(-self.fillet, quality=96)
        near = CrossSection.square((40, 5)).translate((-20, self.root))
        return (self.body + (filled ^ near)) ^ CrossSection.square((40, 40)).translate((-20, self.root))

    @cached_property
    def slot(self) -> CrossSection:
        a, b = (float(v) for v in self.across(self.root))
        mid = (a + b) / 2
        behind = outline([(mid, -30), (20, -30), (20, 20), (-0.55, 20), (-0.55, 5), (-0.05, 1.5), (0.25, -3), (mid, self.root)])

        def room(x: float, way: int) -> CrossSection:
            """For the fillet, with a ceiling of 45 degrees that runs on into the finger's place."""
            r, up = self.fillet, self.root + self.fillet
            p = [(x - way * r, self.root), (x + way * r, self.root), (x + way * r, up), (x - way * r, up + 2 * r)]
            return outline(p if way > 0 else p[::-1])
        out = self.body.offset(self.gap, quality=64) + (self.body.offset(self.back, quality=64) ^ behind)
        out += room(a, -1) + room(b, 1)
        if self.straight:
            points = np.vstack(out.to_polygons())
            x, y = points[points[:, 0].argmax()]
            out += outline([(mid, self.root), (x, self.root), (x, y), (mid, y)])
        return out ^ CrossSection.square((40, 40)).translate((-20, self.root))

    def solid(self, section: CrossSection, wider: float = 0.0) -> Manifold:
        """x outward, y along the pocket's wall, z up."""
        w = self.width + 2 * wider
        return section.extrude(w).translate((0, 0, -w / 2)).rotate((90, 0, 0))

    def bend(self, push: float) -> tuple[float, float]:
        """Force and largest strain with the contact pushed this far out, as a beam: a quick check.
        flexure_stress.py has the fillets and the give of the case around them too."""
        y = np.linspace(self.root, self.contact[1], 400)
        a, b = self.across(y)
        t, arm = b - a, self.contact[1] - y
        turn = arm / (MODULUS * self.width * t ** 3 / 12)       # per newton
        force = push / float(np.trapezoid(turn * arm, y))
        return force, float((force * turn * t / 2).max())


@dataclass(frozen=True)
class Seat:
    """What the fingers of one pocket have in common."""
    name: str
    x: float
    y: float
    r: float
    up: float           # height of the finger's y = 0
    floor: float        # height of the pocket's floor above that
    tilt: float         # outward, around the contact


@dataclass(frozen=True)
class FlexCase(Case):
    """A case with these fingers in the bottom. They change nothing about lid and latch. Settings in mm and degrees."""
    finger: Finger = Finger()
    under: float = 2.0          # below the fingers, at least
    # Where a pocket is too deep for that, the fingers are as high as in the metric ones, and tilted:
    # their lower part would be in the socket's way.
    level: float = -13.0
    tilt: float = 3.0
    slot_wall: float = 0.8      # between slots, and to other voids, hinges and latch: two lines
    slot_side: float = 1.2      # to the outside
    drill: float = 2.0          # diameter of the hole that joins two slots where the wall between them would be thinner
    push: float = 0.2           # with a socket in the pocket

    @cached_property
    def seats(self) -> dict[str, Seat]:
        out = {}
        for t in self.tools:
            if not t.name.endswith(("socket", "12-point")):
                continue
            x0, y0, z0, x1, y1, _ = t.void.bounding_box()
            deep = z0 + self.finger.root < self.under - self.latch.bottom_height
            up = self.level if deep else z0
            out[t.name] = Seat(t.name, (x0 + x1) / 2, (y0 + y1) / 2, (x1 - x0) / 2, up, z0 - up, self.tilt if deep else 0.0)
        return out

    def tilted(self, section: CrossSection, tilt: float) -> CrossSection:
        """Turned around the contact, and then moved until it sticks out as far as before."""
        x, y = self.finger.contact
        side = (self.finger.sides[0] - (x, y)) @ [np.cos(np.radians(tilt)), -np.sin(np.radians(tilt))]
        out = float(side[self.finger.sides[0][:, 1] > 3].min())
        return section.translate((-x, -y)).rotate(tilt).translate((x - out, y))

    def room(self, tilt: float) -> CrossSection:
        """The slot. Its roof goes up towards the pocket and leans bed_overhang, so it prints without support."""
        slot, lean = self.tilted(self.finger.slot, tilt), np.radians(self.bed_overhang)
        points = np.vstack(slot.to_polygons())
        x, y = points[(points @ [np.cos(lean), np.sin(lean)]).argmax()]     # from here on it would lean more
        end = -0.7      # in the pocket, also beside the finger, where the round wall is nearer
        return slot + outline([(end, y - 0.5), (x, y - 0.5), (x, y), (end, y + (x - end) / float(np.tan(lean)))])

    def sections(self, s: Seat) -> tuple[CrossSection, CrossSection]:
        """The slot and its finger. The finger is flat and the pocket round, so above the floor the slot is open to the pocket."""
        opening = CrossSection.square((0.75, 5.6 - s.floor)).translate((-0.7, s.floor))
        # The finger runs on a bit into the case below it. If they only touched, rounding could leave it loose.
        x0, y0, x1, _ = self.finger.shape.bounds()
        foot = CrossSection.square((x1 - x0, 0.05)).translate((x0, y0 - 0.05))
        slot, finger = self.room(s.tilt) + opening, self.tilted(self.finger.shape + foot, s.tilt)
        return slot.simplify(0.004), finger.simplify(0.004)     # the offsets have far more points than it takes

    @cached_property
    def solids(self) -> dict[str, tuple[Manifold, Manifold]]:
        f, out = self.finger, {}
        for name, s in self.seats.items():
            slot, finger = self.sections(s)
            out[name] = f.solid(slot, f.gap), f.solid(finger)
        return out

    def put(self, s: Seat, angle: float) -> tuple[Manifold, Manifold]:
        """The slot and its finger."""
        slot, finger = (m.translate((s.r, 0, s.up)).rotate((0, 0, angle)).translate((s.x, s.y, 0))
                        for m in self.solids[s.name])
        return slot, finger

    @cached_property
    def places(self) -> dict[str, list[float]]:
        with PLACES.open(newline="") as f:
            return {name: [float(a) for a in angles] for name, *angles in list(csv.reader(f))[1:]}

    @cached_property
    def fingers(self) -> dict[str, list[tuple[Manifold, Manifold]]]:
        return {name: [self.put(self.seats[name], a) for a in angles] for name, angles in self.places.items()}

    @cached_property
    def pockets_only(self) -> Manifold:
        return super().bottom

    @cached_property
    def slotted(self) -> Manifold:
        """The bottom without its fingers."""
        return self.pockets_only - union([slot for f in self.fingers.values() for slot, _ in f] + list(self.holes.values()))

    @cached_property
    def pairs(self) -> dict[str, tuple[Manifold, Manifold]]:
        """Slots that could come close."""
        slots = [(s, f"{name} {a:g}", slot) for name, s in self.seats.items() for a, (slot, _) in zip(self.places[name], self.fingers[name])]
        return {f"{n} / {m}": (a, b) for (s, n, a), (t, m, b) in combinations(slots, 2) if np.hypot(s.x - t.x, s.y - t.y) < s.r + t.r + 8}

    @cached_property
    def holes(self) -> dict[str, Manifold]:
        """One for every two slots that come too close, which they only do at a corner and below the pockets' floors. There it
        is solid all around, so a round hole leaves no thin walls. It ends in a point that prints without support."""
        out = {}
        for name, (a, b) in self.pairs.items():
            if a.min_gap(b, 1.0) >= self.slot_wall - 0.005:
                continue
            low, high = (f(m.bounding_box()[i] for m in (a, b)) for f, i in ((max, 2), (min, 5)))
            thin = []
            for z in np.arange(low + 0.01, high, 0.2):
                p, q = (Polygon(max(m.slice(z).to_polygons(), key=len)) for m in (a, b))
                if p.distance(q) < self.slot_wall:
                    u, v = nearest_points(p, q)
                    thin.append(((u.x + v.x) / 2, (u.y + v.y) / 2, z))
            disc = Manifold.cylinder(0.01, self.drill / 2, self.drill / 2, 48)
            point = Manifold.cylinder(self.drill / 2, self.drill / 2, 0, 48)       # 45 degrees
            out[name] = Manifold.batch_hull([disc.translate(at) for at in thin] + [point.translate(thin[-1])])
        return out

    @cached_property
    def springs(self) -> Manifold:
        """All fingers."""
        return union([finger for f in self.fingers.values() for _, finger in f])

    @cached_property
    def bottom(self) -> Manifold:
        return self.slotted + self.springs

    @cached_property
    def stiff(self) -> Manifold:
        return self.slotted

    @cached_property
    def thin(self) -> list[tuple[str, Manifold, float]]:
        return [(f"slot in {name}", slot, self.slot_side) for name, made in self.fingers.items() for slot, _ in made]

    # ------------------------------------------------ what a slot has to stay away from
    @cached_property
    def outside(self) -> Manifold:
        x0, y0, z0, x1, y1, _ = self.blocks[0].bounding_box()
        return box(x0 - 5, x1 + 5, y0 - 5, y1 + 5, z0 - 5, -1) - self.blocks[0]

    @cached_property
    def hardware_cuts(self) -> Manifold:
        return self.blocks[0] - self.fitted[0]

    def near(self, s: Seat) -> tuple[Manifold, Manifold]:
        """All voids but the pocket itself, and the outside, as far as they matter to it."""
        r = s.r + 8
        here = box(s.x - r, s.x + r, s.y - r, s.y + r, -40, 0)
        voids = [t.void for t in self.tools if t.name != s.name] + [self.finger_cut, self.hardware_cuts]
        return union([v ^ here for v in voids]), self.outside ^ here


# ---------------------------------------------------------------- where the fingers go
def patterns() -> Iterator[tuple[tuple[float, ...], float, int]]:
    """Angles, how bad that is compared to four even ones, and after how many degrees it repeats."""
    yield (0, 90, 180, 270), 0.0, 90
    for a in (85, 80, 75, 70):
        yield (-a / 2, a / 2, 180 - a / 2, 180 + a / 2), 0.2 + (90 - a) / 10, 180
    yield (0, 120, 240), 3.0, 120
    for a in (80, 90, 100, 110, 130, 140, 150):
        yield (0, a, a + (360 - a) / 2), 3.0 + abs(120 - a) / 10, 360


def place(c: FlexCase) -> dict[str, list[float]]:
    """Three or four fingers for every pocket. Slots never overlap, and beside the pockets they keep their distance.
    Below the pockets' floors they may come closer: see FlexCase.holes. Prefers four, evenly, on the diagonals."""
    # Of each slot from above: the whole, and only the part beside the pocket, which is less deep.
    deep = {(name, beside): (slot.trim_by_plane((0, 0, 1), c.seats[name].floor) if beside else slot).bounding_box()
            for name, (slot, _) in c.solids.items() for beside in (False, True)}

    def footprint(s: Seat, angle: float, beside: bool) -> Polygon:
        x0, _, _, x1, _, _ = deep[s.name, beside]
        half = c.finger.width / 2 + c.finger.gap
        return affinity.translate(affinity.rotate(rect(s.r + x0, -half, s.r + x1, half), angle, origin=(0, 0)), s.x, s.y)

    def collide(one: tuple[MultiPolygon, MultiPolygon], two: tuple[MultiPolygon, MultiPolygon]) -> bool:
        return bool(one[0].intersects(two[0]) or one[1].distance(two[1]) < c.slot_wall)

    def prints(s: Seat, angles: Sequence[float]) -> tuple[MultiPolygon, MultiPolygon]:
        whole, beside = (MultiPolygon([footprint(s, a, b) for a in angles]) for b in (False, True))
        return whole, beside

    def options(s: Seat) -> list[tuple[list[float], tuple[MultiPolygon, MultiPolygon], float]]:
        voids, outside = c.near(s)
        free: dict[float, bool] = {}

        def ok(a: float) -> bool:
            a %= 360
            if a not in free:
                slot = c.put(s, a)[0]
                free[a] = slot.min_gap(voids, 2.0) >= c.slot_wall and slot.min_gap(outside, 2.0) >= c.slot_side
            return free[a]
        out = []
        for at, bad, repeats in patterns():
            if any(collide(prints(s, [p]), prints(s, [q])) for p, q in combinations(at, 2)):
                continue
            for turned in range(0, repeats, STEP):
                angles = [(a + turned) % 360 for a in at]
                if all(ok(a) for a in angles):
                    off = (at[0] + at[1]) / 2 + turned if len(at) == 4 else 0
                    out.append((angles, prints(s, angles), bad + min(off % 90, -off % 90) / 45))
        return out
    seats = list(c.seats.values())
    with ThreadPoolExecutor(4) as pool:
        found = list(pool.map(options, seats))
    start = np.cumsum([0] + [len(f) for f in found])
    rows: list[int] = []
    cols: list[int] = []
    count = 0

    def at_most_one(which: Sequence[int]) -> None:
        nonlocal count
        rows.extend([count] * len(which))
        cols.extend(which)
        count += 1
    for i in range(len(seats)):
        at_most_one(range(start[i], start[i + 1]))
        for j in range(i):
            if np.hypot(seats[i].x - seats[j].x, seats[i].y - seats[j].y) > seats[i].r + seats[j].r + 8:
                continue
            for k, (_, mine, _) in enumerate(found[i]):
                clash = [int(start[j]) + n for n, (_, theirs, _) in enumerate(found[j]) if collide(mine, theirs)]
                if clash:
                    at_most_one([int(start[i]) + k, *clash])    # of the others there is only one anyway
    cost = np.array([0.01 * bad - 1 for f in found for _, _, bad in f])
    limits = LinearConstraint(coo_matrix((np.ones(len(rows)), (rows, cols)), shape=(count, len(cost))).tocsr(), ub=np.ones(count))
    got = milp(cost, constraints=limits, integrality=np.ones(len(cost)), bounds=Bounds(0, 1), options={"time_limit": 60, "mip_rel_gap": 1e-3})
    every = [(s.name, sorted(angles)) for s, f in zip(seats, found) for angles, _, _ in f]
    return {every[k][0]: every[k][1] for k in np.flatnonzero(got.x > 0.5)}


def write_places(places: dict[str, list[float]], path: Path) -> None:
    with path.open("w", newline="") as f:
        out = csv.writer(f, lineterminator="\n")
        out.writerow(["pocket", "degrees, counterclockwise from the right, seen from above"])
        out.writerows([name, *(f"{a:g}" for a in angles)] for name, angles in places.items())


# ---------------------------------------------------------------- checks
def check(c: FlexCase) -> list[Check]:
    f, seats, slots = c.finger, c.seats, [(name, slot) for name, made in c.fingers.items() for slot, _ in made]
    few = [name for name in seats if len(c.places.get(name, [])) < 3]
    out = [Check("three or four fingers in every pocket", not few and set(c.places) == set(seats),
                 ", ".join(few) or f"{len(slots)} in {len(seats)}")]

    def nearest(name: str) -> tuple[float, float]:
        voids, outside = c.near(seats[name])
        return min(s.min_gap(voids, 4.0) for n, s in slots if n == name), min(s.min_gap(outside, 4.0) for n, s in slots if n == name)
    with ThreadPoolExecutor(4) as pool:
        gaps = dict(zip(c.places, pool.map(nearest, c.places)))
    inner, there = min((g[0], n) for n, g in gaps.items())
    outer, where = min((g[1], n) for n, g in gaps.items())
    walls = {name: float(a.min_gap(b, 4.0)) for name, (a, b) in c.pairs.items()}
    between, which = min((v, name) for name, v in walls.items() if name not in c.holes)
    out += [Check("walls from slots to other voids, hinges and latch", inner >= c.slot_wall - 0.01, f"{inner:.2f} mm, {there}"),
            Check("walls from slots to the outside", outer >= c.slot_side - 0.01, f"{outer:.2f} mm, {where}"),
            Check("walls between slots", between >= c.slot_wall - 0.01, f"{between:.2f} mm, {which}")]
    if c.holes:
        def around(name: str) -> float:
            """From a hole to everything but the two slots it joins."""
            others = [t.void for t in c.tools] + [slot for _, slot in slots if not any(slot is s for s in c.pairs[name])]
            others += [c.finger_cut, c.hardware_cuts, c.outside, *(h for n, h in c.holes.items() if n != name)]
            return min(float(v.min_gap(c.holes[name], 3.0)) for v in others)
        near, hole = min((around(name), name) for name in c.holes)
        thin = [walls[name] for name in c.holes]
        out.append(Check("walls around the holes that join slots", near >= c.slot_wall - 0.01,
                         f"{near:.2f} mm or more, {hole}; {len(thin)} holes, where the wall would be {min(thin):.2f} to {max(thin):.2f}"))
    low = min(s.bounding_box()[2] for _, s in slots) + c.latch.bottom_height
    out.append(Check("the case goes on below the slots", low >= c.under, f"{low:.2f} mm"))

    def loose(name: str) -> float:
        """Between the fingers of a pocket and the case, above the fillets."""
        s, r = seats[name], seats[name].r + 5
        case = c.slotted ^ box(s.x - r, s.x + r, s.y - r, s.y + r, -40, 0)
        fillets = s.up + f.root + f.fillet + 0.2
        return min(float(finger.trim_by_plane((0, 0, 1), fillets).min_gap(case, 1.0)) for _, finger in c.fingers[name])
    with ThreadPoolExecutor(4) as pool:
        gap, tight = min(zip(pool.map(loose, c.fingers), c.fingers))
    parts = [p for p in c.bottom.decompose() if p.volume() > 0.01]
    out += [Check("gap around the fingers", gap >= f.gap - 0.01, f"{gap:.2f} mm, {tight}"),
            Check("the bottom is one piece", len(parts) == 1, f"{len(parts)}")]

    # Below its contact a finger must not reach the socket, or it could not press where it should.
    real = {t.name: t.real for t in c.tools}
    deepest = 0.0
    for name, made in c.fingers.items():
        s = seats[name]
        below = s.up + f.contact[1] - 3.0
        deepest = max(deepest, *((real[name] ^ finger).trim_by_plane((0, 0, -1), -below).volume() for _, finger in made))
    out.append(Check("sockets clear of the fingers, 3 mm below the contact and lower", deepest < 0.01, f"{deepest:.3f} mm3"))
    proud = -f.contact[0] - CLR / 2
    out.append(Check("a socket pushes the fingers out as far as meant", abs(proud - c.push) < 0.01, f"{proud:.3f} mm"))
    for push, what in ((c.push, "socket stored"), (-f.contact[0], "flush with the wall")):
        force, strain = f.bend(push)
        out.append(Check(f"strain, {what}", strain < 0.005, f"{100 * strain:.2f} % and {force:.2f} N at {push:.2f} mm, as a beam"))
    return out


# ---------------------------------------------------------------- picture
def picture(c: FlexCase, path: Path) -> None:
    cut = -8.5
    fig = plt.figure(figsize=(17, 13.5))
    grid = fig.add_gridspec(3, 4, height_ratios=(1, 1, 1.25))
    for row, title, at in ((0, "The bottom", 0.0), (1, f"Cut open {-cut:g} mm below its face", cut)):
        case, fingers = (m if at == 0 else m.trim_by_plane((0, 0, -1), -at) for m in (c.slotted, c.springs))
        render(fig.add_subplot(grid[row, :]), title, [(case, BOX), (fingers, FINGER)], 62, 0, 2200)
    normal = next(s for s in c.seats.values() if not s.tilt)
    deep = next((s for s in c.seats.values() if s.tilt), None)
    for k, (seat, title) in enumerate(((normal, "Side view of a finger"), (deep, "In the "))):
        if seat is None:
            continue
        title += seat.name.replace("mm socket", " mm pocket") if seat.tilt else ""
        ax = fig.add_subplot(grid[2, 2 * k:2 * k + 2])
        high = -seat.up
        case_ = outline([(-7, -30 + high), (6, -30 + high), (6, high), (0, high), (0, seat.floor), (-7, seat.floor)])
        slot, finger = c.sections(seat)
        for s, color in ((case_ - slot, BOX), (finger, FINGER)):
            for p in s.to_polygons():
                ax.fill(*np.array(p).T, fc=color, ec=INK, lw=0.8)
        ax.plot([0, 0], [seat.floor, high], color="#c0392b", lw=1.8, ls=":")
        ax.set(aspect="equal", title=title + "; dotted: the pocket's wall")
        ax.axis("off")
    fig.tight_layout()
    fig.savefig(path, dpi=90)
    plt.close(fig)
