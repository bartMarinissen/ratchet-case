"""The flexing latch (latch_flex.py) with what holds the case shut. For PETG.

  uv run latch_catch.py               build and check the three test pieces
  uv run latch_catch.py click=0.3     the same with other settings

Two things share the work:

- Teeth on the sides of the recess in the bottom half, with faces at 45 degrees, sit in
  notches in the latch's side edges, right below the legs. They carry the pull when the lid
  is pulled up. Their faces curve about the axis, so pulling does not swing the latch open.
  Their undersides are slight wedges, that pull the lid down over the last bit of closing.
- A post on the back wall of the recess sticks through the latch, between two prongs. A ball
  on each prong sits in a dimple in the post. That only keeps the latch from swinging open.

The prongs are fixed at both ends. The ends turn outward by 60 degrees, so a prong can bow
without being stretched. All corners there are 120 degrees, like the post's outline. The
underside of the post slopes in the side view too, so that it prints without support.
"""
import sys
from dataclasses import dataclass
from functools import cached_property
from pathlib import Path

import numpy as np
from manifold3d import CrossSection, Manifold, OpType

import latch_flex
from hinge_flats import Check, overhang, show
from hinge_shapes import both, box, export, turn
from latch_flex import FlexLatch

OUT = Path(__file__).parent / "case" / "latch_catch"
RISE = float(np.tan(np.radians(30)))        # of the faces that lean 60 degrees from upright


def polygon(points: np.ndarray | list[tuple[float, float]]) -> CrossSection:
    """Either way round."""
    p = np.asarray(points, float)
    area = np.dot(p[:, 0], np.roll(p[:, 1], -1)) - np.dot(p[:, 1], np.roll(p[:, 0], -1))
    return CrossSection([p if area > 0 else p[::-1]])


def flat(c: CrossSection, y0: float, y1: float) -> Manifold:
    """An outline seen from the front, x and z, made solid from y0 to y1."""
    return c.extrude(y1 - y0).rotate((90, 0, 0)).translate((0, y1, 0))


def hexagon(half: float, low: float, high: float) -> CrossSection:
    """Point up and point down; low and high are the heights of its corners at the sides."""
    tip = half * RISE
    return polygon([(0, low - tip), (half, low), (half, high), (0, high + tip), (-half, high), (-half, low)])


@dataclass(frozen=True)
class CatchLatch(FlexLatch):
    """Settings in mm, besides those of FlexLatch. Heights are from the axis."""
    length: float = 25.5
    flange: float = 1.95            # with its gaps, the slit is 2.25 mm wide
    slit_depth: float = 19.55       # level with the bottom of the slits along the prongs
    slit_bend: float = 4.0          # radius of all bends in the slits, on their middle line: stress relief
    ear: float = 7.0
    jog_from: float = 2.75          # so that the slits' two slanted parts mirror each other about the prongs' middle
    leg: float = 5.0
    bottom_height: float = 24       # of the bottom half, below the lid
    nail: float = 1.2               # bevel for a fingernail at the latch's lower rear edge
    tooth: float = 2.0              # how far the teeth stick in
    tooth_z: float = -21.25
    tooth_gap: float = 0.15
    preload: float = 0.05           # how far the teeth pull the lid down, once the ears rest on the flanges
    ear_give: float = 0.12          # what the ears give before that: the pull at the cones pushes them in
    tooth_slope: float = 1 / 12     # of the teeth's undersides, front to back; pulls the lid down gradually
    tooth_tip: float = 0.5          # radius of the tips; the notches get it too, as stress relief
    post: float = 6.0               # width
    corner_high: float = -5.15      # where the prongs turn; the post's corners at the front too
    corner_low: float = -16.35
    post_gap: float = 0.25          # to the prongs
    tip_gap: float = 0.5            # above and below the post
    prong: float = 0.8              # width; two lines of a 0.4 mm nozzle
    prong_gap: float = 0.8          # width of the slits along the prongs
    prong_ends: float = 4.0         # length of the ends that turn out, measured sideways
    prong_bend: float = 1.6         # radius of the turn, on the middle line
    ball: float = 2.5               # radius
    ball_root: float = 2.0          # fillet where the ball meets the prong; the strain peaks there
    dimple_gap: float = 0.05        # room for the ball in its dimple
    click: float = 0.25             # how far each prong bends to let the post through

    # ------------------------------------------------ sizes that follow
    @property
    def rear(self) -> float:
        """The latch's rear face."""
        return self.plate - self.snap.radius

    @property
    def wall(self) -> float:
        """The back wall of the recess in the bottom half."""
        return self.rear + self.snap.radial_gap

    @property
    def under(self) -> float:
        """The underside of the case."""
        return -self.axis_height - self.bottom_height

    @property
    def ball_at(self) -> tuple[float, float, float]:
        """Centre of the +X ball."""
        face = self.post / 2 + self.post_gap
        return face - self.post_gap - self.click + self.ball, self.rear - self.plate / 2, (self.corner_low + self.corner_high) / 2

    @cached_property
    def slit_corners(self) -> np.ndarray:
        """Of the +X slit's middle line: down, out by jog_angle, down, and back in just as far."""
        r, x, a = self.slit / 2, self.x_in - self.slit / 2, np.radians(self.jog_angle)
        out = self.ear - self.leg
        slant = out / float(np.tan(a))
        high = -self.jog_from - r * float(np.tan(a / 2))    # so that ear and leg keep their thickness
        end = r - self.slit_depth
        return np.array([(x, 20), (x, high), (x + out, high - slant), (x + out, end + slant), (x, end)])

    @cached_property
    def slit_line(self) -> np.ndarray:
        """That line with its bends rounded."""
        p = self.slit_corners
        line = [p[0]]
        for a, b, c in zip(p, p[1:], p[2:]):
            u, v = (a - b) / np.linalg.norm(a - b), (c - b) / np.linalg.norm(c - b)
            half = np.arccos(np.clip(u @ v, -1, 1)) / 2         # of the corner
            middle = b + (u + v) / np.linalg.norm(u + v) * self.slit_bend / np.sin(half)
            start, stop = (b + w * self.slit_bend / np.tan(half) - middle for w in (u, v))
            for t in np.linspace(0, 1, 24):
                way = start * (1 - t) + stop * t
                line.append(middle + way / np.linalg.norm(way) * self.slit_bend)
        return np.array([*line, p[-1]])

    @cached_property
    def slit_outline(self) -> CrossSection:
        dots = [CrossSection.circle(self.slit / 2, 128).translate((float(x), float(z))) for x, z in self.slit_line]
        return CrossSection.batch_boolean([CrossSection.batch_hull([a, b]) for a, b in zip(dots, dots[1:])], OpType.Add)

    # ------------------------------------------------ prongs
    @cached_property
    def prong_line(self) -> tuple[np.ndarray, np.ndarray]:
        """The middle line of the +X prong, top to bottom, and the direction to the post."""
        x, run, r = self.post / 2 + self.post_gap + self.prong / 2, self.prong_ends, self.prong_bend
        cut = r * RISE                      # the line turns by 60 degrees
        turns = np.radians(np.linspace(0, 60, 25))
        top = [(x + r - r * np.cos(a), self.corner_high - cut + r * np.sin(a)) for a in turns[::-1]]
        low = [(x + r - r * np.cos(a), self.corner_low + cut - r * np.sin(a)) for a in turns]
        line = np.array([(x + run, self.corner_high + run * RISE), *top, *low, (x + run, self.corner_low - run * RISE)])
        side = [(-np.sin(np.radians(30)), np.cos(np.radians(30)))]
        side += [(-np.cos(a), np.sin(a)) for a in turns[::-1]] + [(-np.cos(a), -np.sin(a)) for a in turns]
        side += [(-np.sin(np.radians(30)), -np.cos(np.radians(30)))]
        return line, np.array(side)

    def along(self, a: float, b: float) -> CrossSection:
        """A strip along both prongs, from a to b off the middle line, towards the post."""
        line, side = self.prong_line
        strip = polygon(np.vstack([line + a * side, (line + b * side)[::-1]]))
        return strip + strip.mirror((1, 0))

    @cached_property
    def slits(self) -> CrossSection:
        """On both sides of the prongs. Their ends are round, so the prongs' roots are too."""
        t, g = self.prong / 2, self.prong_gap
        r = 0.49 * g
        return CrossSection.batch_boolean(
            [self.along(a, b).offset(-r).offset(r, quality=64) for a, b in ((t, t + g), (-t - g, -t))], OpType.Add)

    def bar(self, grow: float, y0: float, y1: float) -> Manifold:
        """The post, or with grow the room for it: a hexagon from the front, whose underside
        also rises from the back wall to the front."""
        tip = self.tip_gap * 2 * RISE - self.post_gap * RISE if grow else 0.0
        depth = self.wall - self.front

        def at(y: float) -> Manifold:
            low = self.corner_low - RISE * depth + RISE * (self.wall - y)
            return flat(hexagon(self.post / 2 + grow, low - tip, self.corner_high + tip), y - 0.001, y + 0.001)
        # Hollow at the top, for the round part of the latch to turn.
        room = CrossSection.circle(self.snap.radius + (0.0 if grow else self.snap.radial_gap), 256)
        return Manifold.batch_hull([at(y0), at(y1)]) - self.solid(room, self.post)

    @property
    def front(self) -> float:
        """The front of the post, just behind the front of the case."""
        return -self.snap.radius + 0.3

    @cached_property
    def balls(self) -> Manifold:
        """With a fillet around each, and a stub inside the prong."""
        r, f = self.ball, self.ball_root
        deep = r - self.post_gap - self.click               # the centre is this far inside the prong
        out = float(np.sqrt((r + f) ** 2 - (f + deep) ** 2))
        a1 = float(np.arctan2(out, f + deep))               # where the fillet meets the ball
        ball = [(r * np.sin(a), r * np.cos(a) - deep) for a in np.linspace(0, a1, 24)]
        fillet = [(out - f * np.sin(a), f - f * np.cos(a)) for a in np.linspace(a1, 0, 24)[1:]]
        shape = polygon([(0, -0.3), *ball, *fillet, (out, -0.3)])
        x, y, z = self.ball_at
        return both(shape.revolve(96).rotate((0, -90, 0)).translate((x - deep, y, z)))

    @property
    def take_up(self) -> float:
        """How much teeth and notches overlap when closed, up and down."""
        return self.ear_give + self.preload

    def teeth(self, grow: float) -> Manifold:
        """Faces at 45 degrees, curved about the axis. The tips are round, and tooth deep even so.
        The undersides also lean, deeper towards the rear, and so do the faces of the notches
        that rest on them (with grow). Those two stay parallel and overlap by take_up."""
        r = self.tooth_tip
        tip, base = self.width / 2 - self.tooth - r * (2 ** 0.5 - 1), self.width / 2 + 6
        ring = polygon([(-self.tooth_z, tip), (-self.tooth_z + base - tip, base), (-self.tooth_z - base + tip, base)])
        ring = ring.offset(-r).offset(r + grow, quality=64)
        whole = ring.revolve(400).rotate((0, 90, 0))
        shift = -grow * 2 ** 0.5 - self.take_up if grow else 0.0
        middle = (self.rear - self.snap.radius) / 2

        def lean(p: np.ndarray) -> np.ndarray:
            far = np.hypot(p[:, 1], p[:, 2])
            along = far * np.arctan2(p[:, 1], -p[:, 2])         # from straight below the axis, to the rear
            under = np.clip((far + self.tooth_z) / (0.7 * r) / 2 + 0.5, 0, 1)
            more = under * (shift + self.tooth_slope * np.clip(along - middle, -4, 4))
            if grow:
                more -= (1 - under) * self.take_up          # keeps the gap above the tooth, once pulled down
            more *= p[:, 2] < 0
            moved: np.ndarray = p * np.stack([np.ones(len(p)), 1 + more / far, 1 + more / far], axis=1)
            return moved
        return both(whole.warp_batch(lean) ^ box(0, 60, -15, 15, -60, 0))

    # ------------------------------------------------ parts
    @cached_property
    def bare(self) -> Manifold:
        """The latch without its balls."""
        m = super().latch - flat(self.slits, -9, 9) - self.bar(self.post_gap, -6, 9) - self.teeth(self.tooth_gap)
        edge = Manifold.cube((90, self.nail * 2 ** 0.5, self.nail * 2 ** 0.5), True).rotate((45, 0, 0))
        return m - edge.translate((0, self.rear, -self.length))

    @cached_property
    def latch(self) -> Manifold:
        return self.bare + self.balls

    @cached_property
    def bottom(self) -> Manifold:
        """A piece of the bottom half, as wide and deep as the test lid."""
        w = self.width / 2
        x, _, _, _, y1, _ = self.block.bounding_box()
        top, front = -self.axis_height, -self.snap.radius
        m = box(x, -x, front, y1, self.under, top) - box(-w, w, front - 9, self.wall, self.under - 1, 0)
        # Room for the round part to turn.
        swing = [self.profile.offset(self.snap.radial_gap, quality=64).rotate(-float(a)) for a in np.arange(0, self.swing + 1)]
        m -= self.solid(CrossSection.batch_boolean(swing, OpType.Add), w)
        m += self.teeth(0) ^ box(-w - 1, w + 1, front, self.wall + 1, self.under, top)
        x, y, z = self.ball_at
        dimple = Manifold.sphere(self.ball + self.dimple_gap, 96).translate((x, y, z - self.take_up))
        return m + (self.bar(0, self.front, 3.0) - both(dimple))


def check(l: CatchLatch) -> list[Check]:
    out = latch_flex.check(l)

    def add(what: str, ok: object, detail: str) -> None:
        out.append(Check(what, bool(ok), detail))

    add("bottom is one solid", len(l.bottom.decompose()) == 1, f"{l.bottom.volume() / 1000:.1f} cm3")
    # The preload is an overlap on purpose: moved down by take_up, the latch must be clear.
    down = l.latch.translate((0, 0, -l.take_up - 0.01))
    hit = (down ^ l.bottom).volume()
    add("closed: latch and bottom clear, once pulled tight", hit < 0.01, f"{hit:.3f} mm3")
    tight = next(d for d in np.arange(0, 1, 0.01) if (l.bare.translate((0, 0, -float(d))) ^ l.bottom).volume() < 0.01)
    add("teeth pull the lid down", abs(tight - l.take_up) < 0.021, f"by {tight:.2f} mm: {l.ear_give:g} for the ears, {l.preload:g} of preload")
    give = l.allows(0)
    add("that is what the ears give", abs(give - l.ear_give) < 0.03, f"{give:.2f} mm")
    angles = np.arange(0, l.swing + 0.5, 0.5)
    hits = [(turn(l.bare, a) ^ l.bottom).volume() for a in angles]
    first = max(a for a, h in zip(angles, hits) if h > 0.001)
    travel = float(np.radians(first)) * -l.tooth_z
    add("swings past teeth and post, balls apart", travel < 3, f"clear down to {first:.1f} deg; tightens over the last {travel:.1f} mm")
    room = l.tooth_slope * l.plate - l.take_up
    add("teeth enter with room", room > 0.15, f"{room:.2f} mm where they first meet")
    lean = float(np.degrees(np.arctan(l.tooth_slope)))
    add("preload cannot push the latch open", lean < 8, f"faces lean {lean:.1f} deg; friction of 0.3 holds up to 16.7")
    hit = max((turn(l.balls, a) ^ l.bottom).volume() for a in np.arange(1, 8, 0.5))
    add("balls catch on the post", hit > 0.1, f"overlap up to {hit:.2f} mm3; each prong has to bend {l.click:g} mm")
    low = l.slit_outline.bounds()[1], l.slits.bounds()[1]
    add("ear slits end level with the prongs", abs(low[0] - low[1]) < 0.05, f"at {low[0]:.2f} and {low[1]:.2f} mm")
    room = l.prong_gap - l.click
    add("room for the prongs to bend", room > 0.2, f"{room:.2f} mm left in the slits")
    steep = overhang(l.bottom, 52)
    add("bottom prints without support", steep < 0.5, f"{steep:.2f} mm2 leans more than 52 deg, upright; the post's underside leans 51")
    return out


def main() -> None:
    l = CatchLatch(**{k: float(v) for k, v in (a.split("=") for a in sys.argv[1:])})     # type: ignore[arg-type]
    OUT.mkdir(parents=True, exist_ok=True)
    export(l.lid.rotate((180, 0, 0)), OUT / "test_lid.stl")
    export(l.latch.rotate((90, 0, 0)), OUT / "test_latch.stl")
    export(l.bottom, OUT / "test_bottom.stl")
    show(check(l))


if __name__ == "__main__":
    main()
