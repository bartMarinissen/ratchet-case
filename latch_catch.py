"""The flexing latch (latch_flex.py) with what holds the case shut. For PETG.

  uv run latch_catch.py               build and check the three test pieces
  uv run latch_catch.py click=0.3     the same with other settings

Two things share the work:

- Teeth on the sides of the recess in the bottom half, with faces at 45 degrees, sit in
  notches in the latch's side edges, right below the legs. They carry the pull when the lid
  is pulled up. Their faces curve about the axis, so pulling does not swing the latch open.
  Their undersides have a slight ramp, that pulls the lid down while closing.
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
from hinge_behind import cut
from hinge_flats import Check, overhang, show, smallest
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
    width: float = 50
    length: float = 25.5
    flange: float = 1.95            # with its gaps, the slit is 2.25 mm wide
    slit_depth: float = 19.55       # level with the bottom of the slits along the prongs
    slit_bend: float = 4.0          # radius of all bends in the slits, on their middle line: stress relief
    ear: float = 7.0
    jog_from: float = 2.75          # so that the slits' two slanted parts mirror each other about the prongs' middle
    leg: float = 5.0
    backing: float = 2.5            # width of the round part beside each slit, for the flange to lean on
    bottom_height: float = 24       # of the bottom half, below the lid
    nail: float = 1.2               # bevel for a fingernail at the latch's lower rear edge
    scallop: float = 0.0            # depth of a dip for a fingertip in the lower edge, which is then rounded too; 0 for none
    scallop_width: float = 18.0
    tooth: float = 2.0              # how far the teeth stick in
    tooth_z: float = -21.25
    tooth_gap: float = 0.15
    preload: float = 0.05           # overlap of teeth and notches when closed, up and down: pulls the lid down; below 0: room
    tooth_slope: float = 1 / 12     # of the ramps that lead to it
    tooth_tip: float = 0.5          # radius of the tips; the notches get it too, as stress relief
    post: float = 6.0               # width
    corner_high: float = -5.15      # where the prongs turn; the post's corners at the front too
    corner_low: float = -16.35
    proud: float = -0.3             # how far the post sticks out of the latch; below 0: behind its face
    post_top: bool = False          # whether the top of the post slopes like its underside
    post_bevel: bool = False        # whether its sides are bevelled by 30 degrees in front of the dimples
    post_crest: float = 0.2         # what is left between dimple and bevel
    post_gap: float = 0.25          # to the prongs
    tip_gap: float = 0.5            # above and below the post
    prong: float = 0.8              # width; two lines of a 0.4 mm nozzle
    prong_gap: float = 0.8          # width of the slits along the prongs
    prong_ends: float = 4.0         # length of the ends that turn out, measured sideways
    prong_bend: float = 1.6         # radius of the turn, on the middle line
    ball: float = 2.5               # radius
    ball_back: float = 0.0          # how far the balls sit behind the middle of the latch's thickness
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
        return face - self.post_gap - self.click + self.ball, self.rear - self.plate / 2 + self.ball_back, (self.corner_low + self.corner_high) / 2

    @property
    def tight(self) -> float:
        """How far the closed latch is pulled down on the lid."""
        return max(self.preload, 0.0)

    @cached_property
    def slit_corners(self) -> np.ndarray:
        """Of the +X slit's middle line: down, out by jog_angle, down, and back in just as far."""
        r, x, a = self.slit / 2, self.x_in - self.slit / 2, np.radians(self.jog_angle)
        out = self.ear - self.leg
        if out == 0:
            return np.array([(x, 20), (x, r - self.slit_depth)])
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
        also rises from the back wall to the front. With post_top its top falls as much; both have
        their nominal height at the face of the latch then, however far the post sticks out."""
        tip = self.tip_gap * 2 * RISE - self.post_gap * RISE if grow else 0.0
        face = max(self.front, -self.snap.radius)

        def at(y: float) -> Manifold:
            rise = RISE * (y - face)
            thin = 0.0 if grow else max(0.0, RISE * (self.post_edge - y))   # the bevel in front of the dimples
            low, high = self.corner_low - rise, self.corner_high + (rise if self.post_top else 0.0)
            # The corners shift so that the sloping faces above and below stay where they are.
            shape = hexagon(self.post / 2 + grow - thin, low - tip - RISE * thin, high + tip + RISE * thin)
            return flat(shape, y - 0.001, y + 0.001)
        return Manifold.batch_hull([at(y) for y in sorted({y0, y1, min(max(self.post_edge, y0), y1)})])

    @property
    def post_edge(self) -> float:
        """Where the bevel on the sides of the post starts, going to the front."""
        if not self.post_bevel:
            return self.front
        r = self.ball + self.dimple_gap
        rim = float(np.sqrt(r ** 2 - (self.ball - self.click) ** 2))       # of the dimple
        return self.ball_at[1] - rim - self.post_crest

    @property
    def front(self) -> float:
        """The front of the post."""
        return -self.snap.radius - self.proud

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
        balls = both(shape.revolve(96).rotate((0, -90, 0)).translate((x - deep, y, z)))
        return balls.trim_by_plane((0, -1, 0), -self.rear) if self.ball_back else balls

    def teeth(self, grow: float) -> Manifold:
        """Faces at 45 degrees, curved about the axis. The tips are round, and tooth deep even so.
        With grow, the notches for them. The undersides of the teeth and the faces that rest on
        them overlap by preload. A third of each is a ramp: the front of the tooth, the rear of
        the notch. So over the last third of the way in the overlap stays the same, and before
        that it builds up."""
        r = self.tooth_tip
        tip, base = self.width / 2 - self.tooth - r * (2 ** 0.5 - 1), self.width / 2 + 6
        ring = polygon([(-self.tooth_z, tip), (-self.tooth_z + base - tip, base), (-self.tooth_z - base + tip, base)])
        ring = ring.offset(-r).offset(r + grow, quality=64)
        whole = ring.revolve(1200).rotate((0, 90, 0))
        front, third = -self.snap.radius, self.plate / 3

        def lean(p: np.ndarray) -> np.ndarray:
            far = np.hypot(p[:, 1], p[:, 2])
            along = far * np.arctan2(p[:, 1], -p[:, 2])         # from straight below the axis, to the rear
            under = np.clip((far + self.tooth_z) / (0.7 * r) / 2 + 0.5, 0, 1)
            if grow:
                ramp = np.maximum(along - (self.rear - third), 0)
                more = under * (self.tooth_slope * ramp - grow * 2 ** 0.5) - self.preload
            else:
                more = under * self.tooth_slope * np.minimum(along - (front + third), 0)
            more *= p[:, 2] < 0
            moved: np.ndarray = p * np.stack([np.ones(len(p)), 1 + more / far, 1 + more / far], axis=1)
            return moved
        return both(whole.warp_batch(lean) ^ box(0, 60, -15, 15, -60, 0))

    # ------------------------------------------------ parts
    @cached_property
    def lower_edge(self) -> list[tuple[float, float]]:
        """Of the latch, from the front to the rear: y, and z above its lowest point. A bevel from
        the rear leaves plate - nail, and an arc rounds that off, from the bevel to the front face.
        The arc does not start level with the bed but at `edge` degrees, so it prints on its front."""
        steep, front = float(np.sin(np.radians(self.edge))), -self.snap.radius
        r = (self.plate - self.nail) / (steep + float(np.tan(np.pi / 8)))
        turns = np.radians(np.linspace(-self.edge, 45, 36))
        arc = [(front + r * (steep + float(np.sin(a))), r * (1 - float(np.cos(a)))) for a in turns]
        return [(front - 1, arc[0][1]), *arc, (self.rear + 1, self.nail + 1)]

    @cached_property
    def scoop(self) -> Manifold:
        """All below the lower edge. The scallop is a smooth dip, seen from the front, and that
        edge follows it."""
        # One long body, bent into the dip.
        far, half, line = self.width / 2 + 1, self.scallop_width / 2, self.lower_edge
        below = polygon([*line, (line[-1][0], -6.0), (line[0][0], -6.0)])

        def dip(p: np.ndarray) -> np.ndarray:
            top = self.scallop * (1 + np.cos(np.pi * np.minimum(np.abs(p[:, 0]) / half, 1))) / 2
            moved: np.ndarray = p + np.stack([0 * top, 0 * top, top], axis=1)
            return moved
        long = below.extrude(2 * far, 260).rotate((90, 0, 90)).translate((-far, 0, 0))
        return long.warp_batch(dip).translate((0, 0, -self.length))

    @cached_property
    def bare(self) -> Manifold:
        """The latch without its balls."""
        # The back is flat to the top, but for the ears and what backs the flanges beside them.
        x = self.x_in - self.slit - self.backing
        # Not super().latch: that would be kept as this latch's own `latch`.
        m = self.slitted - box(-x, x, self.rear, 9, -self.length, 9)
        m = m - flat(self.slits, -9, 9) - self.bar(self.post_gap, -6, 9) - self.teeth(self.tooth_gap)
        if self.scallop:
            return m - self.scoop
        edge = Manifold.cube((90, self.nail * 2 ** 0.5, self.nail * 2 ** 0.5), True).rotate((45, 0, 0))
        m = m - edge.translate((0, self.rear, -self.length))
        return m

    @cached_property
    def latch(self) -> Manifold:
        return self.bare + self.balls

    def cut_lid(self, m: Manifold) -> Manifold:
        """Closed lid with this latch's recess, flanges and cones worked in; front at y = -radius."""
        near = self.solid(self.pocket.offset(0.5, quality=64), self.width / 2)
        return m - self.solid(self.pocket, self.width / 2) + (self.flanges ^ near) + self.cones

    def cut_bottom(self, m: Manifold) -> Manifold:
        """Bottom half with the recess, teeth and post worked in; its top at z = -axis_height."""
        w = self.width / 2
        top, front = -self.axis_height, -self.snap.radius
        m = m - box(-w, w, front - 9, self.wall, self.under - 1, 0)
        # Room for the round part to turn.
        swing = [self.profile.offset(self.snap.radial_gap, quality=64).rotate(-float(a)) for a in np.arange(0, self.swing + 1)]
        m -= self.solid(CrossSection.batch_boolean(swing, OpType.Add), w)
        m += self.teeth(0) ^ box(-w - 1, w + 1, front, self.wall + 1, self.under, top)
        x, y, z = self.ball_at
        dimple = Manifold.sphere(self.ball + self.dimple_gap, 96).translate((x, y, z - self.tight))
        # Its top may not rise above the box.
        return m + (self.bar(0, self.front, 3.0).trim_by_plane((0, 0, -1), -top) - both(dimple))

    @cached_property
    def bottom(self) -> Manifold:
        """A piece of the bottom half, as wide and deep as the test lid."""
        x, _, _, _, y1, _ = self.block.bounding_box()
        return self.cut_bottom(box(x, -x, -self.snap.radius, y1, self.under, -self.axis_height))


@dataclass(frozen=True)
class LongLatch(CatchLatch):
    """The latch of the 2 x 6 case: printed (latch_test.py), and it works well. It needs a higher bottom half
    than CatchLatch, which the larger case keeps. Besides being longer it has a finger scallop, a firmer
    click, a post that springs it open, and room at the teeth instead of a pull on the lid."""
    bottom_height: float = 30
    leg: float = 7.0                # as thick as the ears, so the slits are straight
    flex: float = 0.6               # so that the thicker legs are not strained more
    length: float = 29.5            # to where the rounding below the front of the case starts
    nail: float = 2.2               # the 2.5 mm that is left is round. More would thin the wall below the post
    scallop: float = 2.0
    scallop_width: float = 20.0
    click: float = 0.4
    # The post is long, for less strain in the prongs. Its lower tip is level with the ends of the ear slits.
    corner_high: float = -6.15      # lower, for the slope on the post's top
    corner_low: float = -18.82
    slit_depth: float = 20.55
    post_top: bool = True
    post_bevel: bool = True         # the balls slide down it and push the latch open
    proud: float = 0.3
    tooth_z: float = -12.485        # level with the middle of the post
    preload: float = -0.2           # room below the teeth
    tooth_gap: float = 0.25


def check(l: CatchLatch) -> list[Check]:
    out = latch_flex.check(l)

    def add(what: str, ok: object, detail: str) -> None:
        out.append(Check(what, bool(ok), detail))

    add("bottom is one solid", len(l.bottom.decompose()) == 1, f"{l.bottom.volume() / 1000:.1f} cm3")
    # The preload is an overlap on purpose: moved down by as much, the latch must be clear.
    hit = (l.latch.translate((0, 0, -l.tight - 0.005)) ^ l.bottom).volume()
    add("closed: latch and bottom clear, once pulled tight", hit < 0.01, f"{hit:.3f} mm3")

    def pulled(way: float) -> float:
        """By how much the teeth push the latch down, this many mm of swing before closed."""
        m = turn(l.bare, float(np.degrees(way / -l.tooth_z)))
        return smallest(lambda d: bool((m.translate((0, 0, -d)) ^ l.bottom).volume() < 1e-3), 0.5)
    ways = [part * l.plate / 3 for part in (0, 0.45, 0.9, 1.3, 2)]
    pulls = [pulled(way) for way in ways]
    if l.preload <= 0:
        add("teeth sit loosely in the notches", max(pulls) < 0.003, f"{-l.preload:.2f} mm of room when closed")
    else:
        add("preload constant over the last third", all(abs(p - l.preload) < 0.008 for p in pulls[:3]) and pulls[3] < l.preload - 0.02 and pulls[4] < 0.003,
            ", ".join(f"{p:.3f} at {way:.1f}" for p, way in zip(pulls, ways)) + " mm before closed")
    hit, at = max(((turn(l.bare, a) ^ l.bottom).volume(), a) for a in np.arange(8, l.swing + 0.5, 1))
    add("swings past teeth and post, balls apart", hit < 0.01, f"worst overlap {hit:.3f} mm3 at {at:.0f} deg; from 8 deg on")
    room = l.tooth_slope * l.plate * 2 / 3 - l.preload
    add("teeth enter with room", room > 0.15, f"{room:.2f} mm where they first meet")
    lean = float(np.degrees(np.arctan(l.tooth_slope)))
    add("ramps are shallow", lean < 8, f"{lean:.1f} deg; friction of 0.3 holds up to 16.7")
    x = l.x_in - l.slit - 0.1
    behind = [float((cut(turn(l.bare, a), x) ^ cut(l.flanges, l.x_in - l.slit / 2)).area()) for a in (0, 30, 60, 90, l.swing)]
    add("flanges backed by the middle", min(behind) > 4, ", ".join(f"{b:.1f}" for b in behind) + " mm2 each, from closed to open")
    hit = max((turn(l.balls, a) ^ l.bottom).volume() for a in np.arange(1, 8, 0.5))
    add("balls catch on the post", hit > 0.1, f"overlap up to {hit:.2f} mm3; each prong has to bend {l.click:g} mm")
    low = l.slit_outline.bounds()[1], l.corner_low - l.post / 2 * RISE if l.post_top else l.slits.bounds()[1]
    add(f"ear slits end level with the {'tip of the post' if l.post_top else 'prongs'}", abs(low[0] - low[1]) < 0.05, f"at {low[0]:.2f} and {low[1]:.2f} mm")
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
