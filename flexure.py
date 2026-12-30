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
import shapely
from manifold3d import CrossSection, Manifold
from scipy.interpolate import BSpline
from scipy.optimize import Bounds, LinearConstraint, milp
from scipy.sparse import coo_matrix
from shapely import affinity
from shapely.geometry import MultiPolygon, Polygon
from shapely.geometry import box as rect

from full_case import Case, union
from full_case_draw import BOX, INK, render
from hinge_flats import Check
from hinge_shapes import box, outline
from latch_flex import MODULUS
from layout import CLR

PLACES = Path(__file__).parent / "flexure.csv"
FINGER = "#f08c3e"
STEP = 2.5              # degrees between the places that are tried
LIMIT = 0.01            # strain across the layers: a choice, not a measurement


@dataclass(frozen=True)
class Finger:
    """Settings in mm and degrees."""
    root: float = -14.5         # the slot's lower end
    gap: float = 0.28           # in front of the finger, at the pocket's floor
    side: float = 0.35          # beside it
    stop: float = 0.8           # pushed out this far, the tip meets the back of the slot; from there on it is a lever
    above: float = 0.2          # from the tip up to where the slot's roof starts, at the back
    fillet: float = 0.8         # radius, where the finger meets the slot's lower end
    # Control points of one cubic spline: up the side of the socket, over the part that sticks out, over the tip, and
    # down the back. The part above where it sticks out most is found by calculation, so that the force to push a socket
    # in rises and falls gently: it leans up to 30 degrees where a socket first touches it, and then rounds off slowly.
    spline: tuple[tuple[float, float], ...] = (
        (-2.05, -14.8), (-1.755, -12.899), (-1.211, -9.26), (-0.677, -4.242), (-0.292, 0.323), (-0.568, 2.146),
        (-0.655, 3.288), (-0.837, 4.331), (-0.929, 5.349), (-0.847, 6.42), (-0.44, 7.349), (-0.043, 8.196),
        (0.545, 8.81), (0.696, 7.172), (0.746, 6.534), (0.552, 5.32), (0.431, 4.367), (0.561, 3.304),
        (0.687, 2.152), (0.989, 0.386), (1.129, -4.154), (0.955, -9.207), (0.9, -12.873), (0.85, -14.8))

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

    def sway(self, y: float | np.ndarray) -> np.ndarray:
        """How far it moves outward at this height, as a part of what the contact does: a beam, straight above the contact."""
        at = np.linspace(self.root, self.contact[1], 400)
        a, b = self.across(at)
        turn, move = np.zeros(len(at)), np.zeros(len(at))
        for into, rate in ((turn, (self.contact[1] - at) / (b - a) ** 3), (move, turn)):
            into[1:] = np.cumsum((rate[1:] + rate[:-1]) / 2 * np.diff(at))
        above = np.maximum(np.asarray(y) - at[-1], 0)
        return np.asarray((np.interp(y, at, move) + turn[-1] * above) / move[-1])

    def bent(self, push: float) -> CrossSection:
        """The finger without its fillets, with the contact pushed this far out."""
        side, low = self.curve.copy(), self.root - 1
        side[:, 0] += push * self.sway(side[:, 1])
        return CrossSection([np.vstack([side, [(side[-1, 0], low), (side[0, 0], low)]])[::-1]])

    @cached_property
    def body(self) -> CrossSection:
        return self.bent(0.0)

    @cached_property
    def shape(self) -> CrossSection:
        """The finger with its fillets, down to the slot's lower end."""
        foot = CrossSection.square((40, 20)).translate((-20, self.root - 20))
        filled = (self.body + foot).offset(self.fillet, quality=96).offset(-self.fillet, quality=96)
        near = CrossSection.square((40, 5)).translate((-20, self.root))
        return (self.body + (filled ^ near)) ^ CrossSection.square((40, 40)).translate((-20, self.root))

    @cached_property
    def tip(self) -> float:
        """The height where it meets the slot's back."""
        tip = self.curve[self.curve[:, 1] > self.contact[1]]
        return float(tip[(tip[:, 0] + self.stop * self.sway(tip[:, 1])).argmax(), 1])

    @cached_property
    def behind(self) -> float:
        """x of the slot's back, one flat wall."""
        tip = self.curve[self.curve[:, 1] > self.contact[1]]
        return float((tip[:, 0] + self.stop * self.sway(tip[:, 1])).max())

    @cached_property
    def slot(self) -> CrossSection:
        """Straight on all sides, up to where the roof starts. In front it leans, from the fillet to the pocket's floor."""
        low, high = float(self.across(self.root)[0]) - self.fillet, float(self.across(0.0)[0]) - self.gap
        top = float(self.curve[:, 1].max()) + self.above
        return outline([(low, self.root), (self.behind, self.root), (self.behind, top), (high, top), (high, 0)])

    def bend(self, push: float, width: float) -> tuple[float, float]:
        """Force and largest strain with the contact pushed this far out, as a beam: a quick check, up to the stop.
        flexure_stress.py has the fillets and the give of the case around them too."""
        y = np.linspace(self.root, self.contact[1], 400)
        a, b = self.across(y)
        t, arm = b - a, self.contact[1] - y
        turn = arm / (MODULUS * width * t ** 3 / 12)       # per newton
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
    out: float          # how much further outward the finger stands, so how much less it sticks out
    width: float        # of the finger


def upright(section: CrossSection, width: float) -> Manifold:
    """x outward, y along the pocket's wall, z up."""
    return section.extrude(width).translate((0, 0, -width / 2)).rotate((90, 0, 0))


def shoulder(void: Manifold) -> float:
    """The height from which on it is as wide as it gets."""
    x0, _, low, x1, _, _ = void.bounding_box()
    heights = np.unique(np.round(void.to_mesh().vert_properties[:, 2], 4))
    for z in heights[:-1]:
        a, _, b, _ = void.slice(float(z) + 0.01).bounds()
        if b - a > x1 - x0 - 0.01:
            return float(z)
    return float(low)


@dataclass(frozen=True)
class FlexCase(Case):
    """A case with these fingers in the bottom. They change nothing about lid and latch. Settings in mm and degrees."""
    finger: Finger = Finger()
    # Width of the fingers in the smallest and in the largest pocket. In between it is linear in the pocket's radius.
    finger_min: float = 3.5
    finger_max: float = 8.0
    under: float = 2.0          # below the fingers, at least
    # Where a pocket is too deep for that, the fingers are as high as in the metric ones, and tilted:
    # their lower part would be in the socket's way.
    level: float = -13.0
    tilt: float = 3.0
    # They also stand this much further outward, so that this heavy socket goes in more easily. The back of the slot stays
    # where it is: the tip still meets it just before the finger is flush with the pocket's wall.
    deep_out: float = 0.2
    slot_wall: float = 0.8      # between slots, and to other voids, hinges and latch: two lines
    # Slots that are closer than that to each other are joined: the wall goes as far as it is thinner than open_to.
    # They never overlap.
    open_to: float = 1.2
    apart: float = 0.1
    join_cost: float = 0.5      # joining two pockets is as bad as turning four fingers this many times 45 degrees off the diagonals
    slot_side: float = 1.2      # to the outside
    push: float = 0.65          # with a socket in the pocket

    def has_fingers(self, name: str) -> bool:
        return name.endswith(("socket", "12-point"))

    @cached_property
    def seats(self) -> dict[str, Seat]:
        # The adapter stands on its shoulder, with its stud in a narrower hole below it.
        boxes = {t.name: (t.void.trim_by_plane((0, 0, 1), shoulder(t.void)) if t.name == "adapter" else t.void).bounding_box()
                 for t in self.tools if self.has_fingers(t.name)}
        radii = [(b[3] - b[0]) / 2 for b in boxes.values()]
        out = {}
        for name, (x0, y0, z0, x1, y1, _) in boxes.items():
            deep = z0 + self.finger.root < self.under - self.latch.bottom_height
            up, r = self.level if deep else z0, (x1 - x0) / 2
            width = float(np.interp(r, [min(radii), max(radii)], [self.finger_min, self.finger_max]))
            out[name] = Seat(name, (x0 + x1) / 2, (y0 + y1) / 2, r, up, z0 - up, self.tilt if deep else 0.0, self.deep_out if deep else 0.0, width)
        return out

    def tilted(self, section: CrossSection, tilt: float) -> CrossSection:
        """Turned around the contact, and then moved until it sticks out as far as before."""
        x, y = self.finger.contact
        side = (self.finger.sides[0] - (x, y)) @ [np.cos(np.radians(tilt)), -np.sin(np.radians(tilt))]
        out = float(side[self.finger.sides[0][:, 1] > 3].min())
        return section.translate((-x, -y)).rotate(tilt).translate((x - out, y))

    def to_back(self, points: np.ndarray, tilt: float) -> np.ndarray:
        """How far these points are in front of the back of the slot."""
        wall = self.tilted(CrossSection.square((1, 40)).translate((self.finger.behind, -20)), tilt).to_polygons()[0]
        a, b = wall[np.argsort(wall @ [np.cos(np.radians(tilt)), np.sin(np.radians(tilt))])[:2]]
        return np.asarray(a[0] + (points[:, 1] - a[1]) * (b[0] - a[0]) / (b[1] - a[1]) - points[:, 0])

    def room(self, s: Seat) -> CrossSection:
        """The slot. Its roof goes up towards the pocket and leans bed_overhang, so it prints without support.
        The finger is flat and the pocket round, so above the floor the slot is open to the pocket."""
        slot, lean = self.tilted(self.finger.slot, s.tilt), np.radians(self.bed_overhang)
        slot ^= slot.translate((s.out, 0))      # its front goes along with the finger
        points = np.vstack(slot.to_polygons())
        x, y = points[(points @ [np.cos(lean), np.sin(lean)]).argmax()]     # from here on it would lean more
        half = s.width / 2 + self.finger.side
        end = float(np.sqrt(s.r ** 2 - half ** 2)) - s.r - 0.12     # in the pocket, also beside the finger, where the wall is nearer
        return slot + outline([(end, s.floor), (0.05, s.floor), (0.05, y - 0.5), (x, y - 0.5), (x, y), (end, y + (x - end) / float(np.tan(lean)))])

    def sections(self, s: Seat) -> tuple[CrossSection, CrossSection]:
        """The slot and its finger."""
        # The finger runs on a bit into the case below it. If they only touched, rounding could leave it loose.
        x0, y0, x1, _ = self.finger.shape.bounds()
        foot = CrossSection.square((x1 - x0, 0.05)).translate((x0, y0 - 0.05))
        finger = self.tilted(self.finger.shape + foot, s.tilt).translate((s.out, 0))
        return self.room(s).simplify(0.004), finger.simplify(0.004)     # the offsets have far more points than it takes

    @cached_property
    def solids(self) -> dict[str, tuple[Manifold, Manifold]]:
        f, out = self.finger, {}
        for name, s in self.seats.items():
            slot, finger = self.sections(s)
            out[name] = upright(slot, s.width + 2 * f.side), upright(finger, s.width)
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

    def joint(self, a: Manifold, b: Manifold, high: float) -> Manifold:
        """Takes away the wall between two slots as far as it is too thin, up to where their roofs start. At any height a
        slot is a rectangle. So this is a row of simple blocks, with a pointed roof that leans bed_overhang."""
        low = max(a.bounding_box()[2], b.bounding_box()[2])
        blocks, under, last = [], None, 0.0
        for z in np.linspace(low, high - 0.01, 60):
            one, two = (shapely.union_all([Polygon(p) for p in m.slice(z + 0.001).to_polygons()]) for m in (a, b))
            if one.is_empty or two.is_empty or one.distance(two) >= self.slot_wall:
                if under is None:
                    continue        # a tilted slot does not start at one height
                break
            # The sides of both, as far as they are near the other one. A bit into the slots, so that all is one.
            points = np.vstack([shapely.get_coordinates(p.buffer(-0.02, join_style="mitre").exterior.intersection(q.buffer(self.open_to)))
                                for p, q in ((one, two), (two, one))])
            if under is not None:
                blocks.append(Manifold.hull_points(np.vstack([np.insert(q, 2, h, axis=1) for q, h in ((under, last), (points, z))])))
            under, last = points, z
        if under is None:
            return Manifold()
        # The ridge runs from slot to slot, over the middle of the opening.
        near, far = (np.array(shapely.get_coordinates(shapely.shortest_line(p, q))) for p, q in
                     [[Polygon(m.slice(last + 0.001).to_polygons()[0]) for m in pair] for pair in ((a, b), (b, a))])
        way = (near[1] - near[0]) / np.linalg.norm(near[1] - near[0])
        side, middle = np.array([-way[1], way[0]]), (under.max(0) + under.min(0)) / 2
        off, along = (under - middle) @ side, (under - middle) @ way
        off_middle, half = (off.max() + off.min()) / 2, (off.max() - off.min()) / 2
        ridge = [middle + side * off_middle + way * v for v in (along.min(), along.max())]
        up = half / float(np.tan(np.radians(self.bed_overhang)))
        blocks.append(Manifold.hull_points(np.vstack([np.insert(under, 2, last, axis=1), np.insert(np.array(ridge), 2, last + up, axis=1)])))
        return union(blocks)

    @cached_property
    def joints(self) -> list[tuple[str, str, Manifold]]:
        slots = [(name, slot) for name, made in self.fingers.items() for slot, _ in made]
        close = [(a, b) for a, b in combinations(slots, 2) if a[1].min_gap(b[1], 1.0) < self.slot_wall - 0.005]
        roof = float(self.finger.curve[:, 1].max()) + self.finger.above
        return [(a[0], b[0], self.joint(a[1], b[1], roof + min(self.seats[a[0]].up, self.seats[b[0]].up))) for a, b in close]

    @cached_property
    def pockets_only(self) -> Manifold:
        bottom: Manifold = super().bottom
        self.__dict__.pop("bottom")     # or it would be remembered as the bottom of this case
        return bottom

    @cached_property
    def slotted(self) -> Manifold:
        """The bottom without its fingers."""
        return self.pockets_only - union([*(slot for f in self.fingers.values() for slot, _ in f), *(m for *_, m in self.joints)])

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
        return [(f"slot in {name}", slot, self.slot_side) for name, made in self.fingers.items() for slot, _ in made] + [
            (f"joint of {a} and {b}", m, self.slot_side) for a, b, m in self.joints]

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
    """Angles, how bad that is compared to four even ones, and after how many degrees it repeats. Always two opposed pairs."""
    yield (0, 90, 180, 270), 0.0, 90
    for a in np.arange(87.5, 59, -2.5):
        yield (-a / 2, a / 2, 180 - a / 2, 180 + a / 2), 0.2 + (90 - a) / 10, 180


def place(c: FlexCase) -> dict[str, list[float]]:
    """Two opposed pairs of fingers for every pocket, so that no slots overlap. Prefers them evenly, on the diagonals, and few joined slots."""
    def footprint(s: Seat, angle: float) -> Polygon:
        x0, _, _, x1, _, _ = c.solids[s.name][0].bounding_box()
        half = s.width / 2 + c.finger.side
        return affinity.translate(affinity.rotate(rect(s.r + x0, -half, s.r + x1, half), angle, origin=(0, 0)), s.x, s.y)

    def options(s: Seat) -> list[tuple[list[float], MultiPolygon, float]]:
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
            gaps = [footprint(s, p).distance(footprint(s, q)) for p, q in combinations(at, 2)]
            if min(gaps) < c.apart:
                continue
            bad += c.join_cost * sum(g < c.slot_wall for g in gaps)
            for turned in np.arange(0, repeats, STEP):
                angles = [float(a + turned) % 360 for a in at]
                if all(ok(a) for a in angles):
                    off = (at[0] + at[1]) / 2 + turned
                    out.append((angles, MultiPolygon([footprint(s, a) for a in angles]), bad + min(off % 90, -off % 90) / 45))
        return out
    seats = list(c.seats.values())
    with ThreadPoolExecutor(4) as pool:
        found = list(pool.map(options, seats))
    start = np.cumsum([0] + [len(f) for f in found])
    many = int(start[-1])
    rows: list[int] = []
    cols: list[int] = []
    values: list[float] = []
    count = joints = 0

    def at_most_one(which: Sequence[int], unless: int | None = None) -> None:
        """Of these options. Unless this joint is made."""
        nonlocal count
        cols.extend(which)
        values.extend([1.0] * len(which))
        if unless is not None:
            cols.append(unless)
            values.append(-1.0)
        rows.extend([count] * (len(cols) - len(rows)))
        count += 1
    for i in range(len(seats)):
        at_most_one(range(start[i], start[i + 1]))
        for j in range(i):
            if np.hypot(seats[i].x - seats[j].x, seats[i].y - seats[j].y) > seats[i].r + seats[j].r + 8:
                continue
            theirs = np.array([shape for _, shape, _ in found[j]], dtype=object)
            used = False
            for k, (_, mine, _) in enumerate(found[i]):
                far = shapely.distance(mine, theirs)
                for closer, joint in ((c.apart, None), (c.slot_wall, many + joints)):
                    clash = [int(start[j]) + int(n) for n in np.flatnonzero(far < closer)]
                    if clash:
                        at_most_one([int(start[i]) + k, *clash], joint)     # of the others there is only one anyway
                        used = used or joint is not None
            joints += used
    cost = np.array([0.01 * bad - 1 for f in found for _, _, bad in f] + [0.01 * c.join_cost] * joints)
    limits = LinearConstraint(coo_matrix((values, (rows, cols)), shape=(count, len(cost))).tocsr(), ub=np.ones(count))
    got = milp(cost, constraints=limits, integrality=np.ones(len(cost)), bounds=Bounds(0, 1), options={"time_limit": 60, "mip_rel_gap": 1e-4})
    every = [(s.name, sorted(angles)) for s, f in zip(seats, found) for angles, _, _ in f]
    return {every[k][0]: every[k][1] for k in np.flatnonzero(got.x[:many] > 0.5)}


def write_places(places: dict[str, list[float]], path: Path) -> None:
    with path.open("w", newline="") as f:
        out = csv.writer(f, lineterminator="\n")
        out.writerow(["pocket", "degrees, counterclockwise from the right, seen from above"])
        out.writerows([name, *(f"{a:g}" for a in angles)] for name, angles in places.items())


# ---------------------------------------------------------------- checks
def groups(c: FlexCase) -> list[list[str]]:
    """The pockets of the slots in each cavity, once for every slot."""
    slots = [(name, slot) for name, made in c.fingers.items() for slot, _ in made]
    cavities = union([*(s for _, s in slots), *(m for *_, m in c.joints)]).decompose()
    return [[name for name, slot in slots if (slot ^ cavity).volume() > 0.5 * slot.volume()] for cavity in cavities]


def backed(c: FlexCase, name: str, angle: float) -> float:
    """How much of a finger's tip still has the slot's back behind it, where they meet."""
    s, f = c.seats[name], c.finger
    high = f.tip
    x = float(c.to_back(np.array([[0.0, high]]), s.tilt)[0])
    strip = CrossSection.square((0.1, s.width)).translate((s.r + x + 0.05, -s.width / 2)).rotate(angle).translate((s.x, s.y))
    gone = [m.slice(s.up + high) ^ strip for a, b, m in c.joints if name in (a, b)]
    return float(1 - sum(g.area() for g in gone) / strip.area())


def check(c: FlexCase) -> list[Check]:
    f, seats, slots = c.finger, c.seats, [(name, slot) for name, made in c.fingers.items() for slot, _ in made]
    few = [name for name in seats if len(c.places.get(name, [])) != 4]
    out = [Check("four fingers in every pocket", not few and set(c.places) == set(seats),
                 ", ".join(few) or f"{len(slots)} in {len(seats)}")]

    def nearest(name: str) -> tuple[float, float]:
        voids, outside = c.near(seats[name])
        return min(s.min_gap(voids, 4.0) for n, s in slots if n == name), min(s.min_gap(outside, 4.0) for n, s in slots if n == name)
    with ThreadPoolExecutor(4) as pool:
        gaps = dict(zip(c.places, pool.map(nearest, c.places)))
    inner, there = min((g[0], n) for n, g in gaps.items())
    outer, where = min((g[1], n) for n, g in gaps.items())
    crooked = [name for name, at in c.places.items() if any((a + 180) % 360 not in at for a in at)]
    out.append(Check("every finger has one opposite", not crooked, ", ".join(crooked) or "all"))
    pairs = [(a[1].min_gap(b[1], 4.0), f"{a[0]} / {b[0]}") for a, b in combinations(slots, 2)
             if np.hypot(seats[a[0]].x - seats[b[0]].x, seats[a[0]].y - seats[b[0]].y) < seats[a[0]].r + seats[b[0]].r + 8]
    between, which = min(pairs)
    void = union([*(s for _, s in slots), *(m for *_, m in c.joints)])
    cavities = void.decompose()
    boxes = [m.bounding_box() for m in cavities]
    left = min((a.min_gap(b, 2.0) for (a, p), (b, q) in combinations(list(zip(cavities, boxes)), 2)
                if max(p[0] - q[3], q[0] - p[3], p[1] - q[4], q[1] - p[4]) < 2), default=2.0)
    held = min((backed(c, name, a), name) for name, at in c.places.items() for a in at)
    everything = union([t.void for t in c.tools if t.name not in seats] + [c.finger_cut, c.hardware_cuts])
    joined = [min(m.min_gap(everything, 4.0), *(m.min_gap(t.void, 4.0) for t in c.tools if t.name in seats and t.name not in (a, b)))
              for a, b, m in c.joints]
    out += [Check("walls from slots to other voids, hinges and latch", inner >= c.slot_wall - 0.01, f"{inner:.2f} mm, {there}"),
            Check("walls from slots to the outside", outer >= c.slot_side - 0.01, f"{outer:.2f} mm, {where}"),
            Check("slots do not overlap", between >= c.apart - 0.01, f"{between:.2f} mm, {which}"),
            Check("walls between slots that are not joined", left >= c.slot_wall - 0.01, f"{left:.2f} mm, with {len(c.joints)} joints made"),
            Check("the tip still has half of its wall behind it", held[0] >= 0.5, f"{100 * held[0]:.0f} % of its width, {held[1]}"),
            Check("walls from joints to other voids", min(joined, default=9.0) >= c.slot_wall - 0.01, f"{min(joined, default=9.0):.2f} mm"),
            Check("no more than two slots of a pocket in one cavity", max((max(g.count(n) for n in g) for g in groups(c)), default=1) <= 2,
                  f"the largest cavity has {max((len(g) for g in groups(c)), default=1)} slots")]
    above = min((-s.up - max(float(y) for p in c.room(s).to_polygons() for x, y in p if x < 0.06), name) for name, s in seats.items())
    out.append(Check("the case goes on above the slots, at the pocket's edge", above[0] >= c.slot_side, f"{above[0]:.2f} mm, {above[1]}"))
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
    out += [Check("gap around the fingers", gap >= min(f.gap, f.side) - 0.01, f"{gap:.2f} mm, {tight}"),
            Check("the bottom is one piece", len(parts) == 1, f"{len(parts)}")]

    # Below its contact a finger must not reach the socket, or it could not press where it should.
    real = {t.name: t.real for t in c.tools}
    deepest = 0.0
    for name, s in seats.items():
        bent = upright(c.tilted(f.bent(c.push - s.out), s.tilt), s.width).translate((s.r + s.out, 0, s.up)).trim_by_plane((0, 0, -1), -(s.up + f.contact[1] - 3.0))
        for a in c.places[name]:
            deepest = max(deepest, (real[name] ^ bent.rotate((0, 0, a)).translate((s.x, s.y, 0))).volume())
    out.append(Check("sockets clear of the bent fingers, 3 mm below the contact and lower", deepest < 0.01, f"{deepest:.3f} mm3"))
    proud = -f.contact[0] - CLR / 2
    out.append(Check("a socket pushes the fingers out as far as meant", abs(proud - c.push) < 0.01, f"{proud:.3f} mm"))
    out.append(Check("the fillets fit in the slot", float(f.across(f.root)[1]) + f.fillet <= f.behind + 0.02, f"{f.behind:.2f} mm behind the pocket's wall"))
    for push, what in ((c.push, "socket stored"), (f.stop, "where the tip meets the slot's back")):
        force, strain = f.bend(push, c.finger_min)
        out.append(Check(f"strain, {what}", strain < LIMIT, f"{100 * strain:.2f} % and {force:.2f} N at {push:.2f} mm for the narrowest, as a beam"))
    return out


# ---------------------------------------------------------------- pictures
def plan(c: FlexCase, path: Path) -> None:
    """All fingers and slots from above."""
    fig, ax = plt.subplots(figsize=(17, 6.6))

    def add(s: CrossSection, color: str, edge: str, lw: float = 0.8) -> None:
        for p in s.to_polygons():
            ax.fill(*np.array(p).T, fc=color, ec=edge, lw=lw)
    add(c.blocks[0].slice(-9), "#e6e9ec", INK)
    for t in c.tools:
        add(t.void.slice(-3), "white", "#8795a1")
    add(c.finger_cut.slice(-3), "white", "#8795a1")
    slots = [(name, k, slot) for name, made in c.fingers.items() for k, (slot, _) in enumerate(made)]
    for name, k, slot in slots:
        add(slot.project(), "#f9e3cd", "#c9782a")
        s = c.seats[name]
        add(c.fingers[name][k][1].trim_by_plane((0, 0, 1), s.up + s.floor).project(), FINGER, "none")
    for *_, m in c.joints:
        add(m.project(), "#257de0", "#1757ac")
    for s in c.seats.values():
        ax.text(s.x, s.y, s.name.replace(" socket", "").replace(" 12-point", "\n12-pt"), ha="center", va="center", fontsize=9, color=INK)
    ax.set(aspect="equal", title=f"From above. Orange: finger above the pocket's floor. Pale: all of its slot. Blue: a wall under {c.slot_wall:g} mm, taken away")
    ax.axis("off")
    fig.tight_layout()
    fig.savefig(path, dpi=130)
    plt.close(fig)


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
