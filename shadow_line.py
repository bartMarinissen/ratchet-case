"""Air between lid and bottom, and a shadow line around the case.

The lid has a thin rim around its edge, that reaches down in front of a ledge around the bottom and ends just
above it. The halves only touch at two pads beside the latch, and at the hinges. In the lid, walls remain around the
hinges, behind the latch and along the rear bevel; they end just above the bottom.

At the rear corners the line runs on to the outer hinges. What is behind the hinges' axis goes down when the lid opens.
There the line lies lower, or it would have to be some 5 mm high. It goes down in an arc around the hinges' axis, along
which the rim slides, and behind the rim the bottom has a scoop for its way.

Coordinates as in full_case.py.
"""
from dataclasses import dataclass
from typing import TYPE_CHECKING

import numpy as np
from manifold3d import CrossSection, Manifold, OpType

from hinge_behind import cut
from hinge_shapes import both, box, turn

if TYPE_CHECKING:
    from full_case import Case


@dataclass(frozen=True)
class ShadowLine:
    """Settings in mm."""
    air: float = 4.0            # between the bottom's face and the lid's
    ledge: float = 1.0          # its width
    rim: float = 0.8            # thickness of the rim's lower end
    rim_root: float = 1.5       # and above the bottom's face
    drop: float = 1.7           # from the bottom's face to the ledge
    line: float = 0.5           # height of the shadow line, between rim and ledge
    rear_drop: float = 5.27     # at the rear wall: less and the ledge would stop the lid too early
    rear_line: float = 1.0      # more, because a lower rim needs a scoop that reaches the extender
    near: float = 0.5           # room under the walls that remain in the lid
    behind: float = 1.5         # thickness of those walls
    pad: float = 9.0            # width of the pads
    room: float = 0.25          # around the way of the rear corners
    stop: float = 0.8           # the rim ends this far from the outer hinges

    def cavity(self, c: "Case") -> Manifold:
        """What the rim encloses."""
        def layer(inset: float, z0: float, z1: float) -> Manifold:
            r = c.corner - inset
            flat = CrossSection.square((c.length - 2 * c.corner, c.depth - 2 * c.corner)).offset(r, quality=128)
            return flat.extrude(z1 - z0).translate((c.corner - c.length / 2, c.corner, z0))
        low = 0.4       # above the step in the bottom by more than its room beside it
        z = low + self.rim_root - self.rim
        return layer(self.rim, -9, low) + layer(self.rim_root, z, self.air) \
            + Manifold.batch_hull([layer(self.rim, low - 0.01, low), layer(self.rim_root, z, z + 0.01)])

    def around(self, c: "Case", rear: float) -> Manifold:
        """Where rim and ledge run: not at the latch, nor between the outer hinges. rear: where they end, from the side."""
        x, w = c.length / 2, c.latch.width / 2
        return both(box(w, x + 1, -1, c.axis_y, -9, 99) + box(x - rear, x + 1, c.axis_y, c.depth + 1, -9, 99))

    def hinge_side(self, c: "Case") -> float:
        """From the side of the case to its outer hinge."""
        return min(c.hinge_xs) + c.length / 2 - c.hinge.x_end - c.hinge.end_gap

    def lid(self, c: "Case", lid: Manifold) -> Manifold:
        x, h, far = c.length / 2, c.hinge, c.depth + 1
        rear = self.hinge_side(c) - self.stop
        above = CrossSection.square((60, 60)).translate((-30, -c.latch.axis_height))
        w, deep = c.latch.width / 2, c.latch.snap.radius + float((c.latch.pocket ^ above).bounds()[2])
        # The front of the hinges' recesses.
        front = c.axis_y - h.radius - h.radial_gap
        keep = [box(-w - self.behind, w + self.behind, -1, deep + self.behind, self.near, self.air),
                both(box(w, w + self.pad, -1, deep + self.behind, 0, self.air)),
                box(rear - x, x - rear, c.axis_y - self.behind, far, self.near, self.air),
                *(box(max(at - h.x_end - self.behind, rear - x), min(at + h.x_end + self.behind, x - rear),
                      front - self.behind, far, self.near, self.air) for at in c.hinge_xs)]
        # The parts of hinges and latch in their recesses stay as they are.
        keep += [box(at - h.x_end, at + h.x_end, front, far, -9, self.air) for at in c.hinge_xs]
        keep.append(box(-w, w, -1, deep, -9, self.air))
        out = lid - (box(-x - 1, x + 1, -1, far, -9, self.air) - Manifold.batch_boolean(keep, OpType.Add))
        # The rim's lower end, seen from the side.
        a, b = self.drop - self.line, self.rear_drop - self.rear_line
        side = self.above(c, a, b, self.air)
        outside = c.blocks[1].slice(1.0).extrude(self.air + 9).translate((0, 0, -9))
        return out + ((outside - self.cavity(c)) ^ side ^ self.around(c, rear))

    def above(self, c: "Case", low: float, rear: float, top: float) -> Manifold:
        """What is above a line that lies this low, and lower from the hinges' axis on; up to top."""
        a = np.linspace(np.arcsin(low / rear), np.pi / 2, 33)
        arc = [(c.axis_y - rear * float(np.cos(t)), -rear * float(np.sin(t))) for t in a]
        x, far = c.length / 2 + 1, c.depth + 2
        # Not along_x(): that takes the hull.
        flat = CrossSection([[(-2, -low), *arc, (far, -rear), (far, top), (-2, top)]])
        return flat.extrude(2 * x).rotate((90, 0, 90)).translate((-x, 0, 0))

    def bottom(self, c: "Case", bottom: Manifold, lid: Manifold) -> Manifold:
        x, far = c.length / 2, c.depth + 1
        rear = self.hinge_side(c) - self.stop + self.room
        # At the rear corners there is no bevel.
        out = bottom + (c.blocks[0] ^ both(box(x - rear, x + 1, c.axis_y - 1, far, -20, 0)))
        over = self.above(c, self.drop, self.rear_drop, 1)
        r = c.corner - self.ledge
        step = CrossSection.square((c.length - 2 * c.corner, c.depth - 2 * c.corner)).offset(r, quality=128).extrude(99)
        out -= (over - step.translate((c.corner - x, c.corner, -50))) ^ self.around(c, rear)
        return out - both(self.scoop(c, lid, rear))

    def scoop(self, c: "Case", lid: Manifold, rear: float) -> Manifold:
        """Room for the lid's rear corner at +X on its way."""
        out, x = [], c.length / 2
        on = c.to_hinge(lid)
        edges = np.linspace(0, rear, 31)
        low = CrossSection.square((9, 14)).translate((0, -9.5))
        sections = [cut(on, x - float(min(max(e, 0.01), rear - self.room - 0.01))) ^ low for e in edges]
        for e0, e1, s0, s1 in zip(edges, edges[1:], sections, sections[1:]):
            s = s0 + s1
            way = CrossSection.batch_boolean([s.rotate(-float(a)) for a in np.arange(0, c.hinge.open_angle + 1, 1.5)], OpType.Add)
            way = way.offset(self.room, quality=32)
            # Its roof leans 45 degrees, to print without support.
            points = np.concatenate(way.to_polygons())
            y, z = self.lip(points)
            if z < 0:
                right = float(s.bounds()[2])
                full = CrossSection.batch_hull([way ^ CrossSection.square((99 + right, 30)).translate((-99, -30)),
                                                CrossSection([[(y, z), (right, z), (right, z + 0.01)]])])
                way += full + CrossSection([[(y, z), (9, z), (9, 1), (y + 1 - z, 1)]])
            out.append(way.extrude(float(e1 - e0) + 0.001).rotate((90, 0, 90)).translate((x - float(e1), 0, 0)))
        return c.from_hinge(Manifold.batch_boolean(out, OpType.Add)).trim_by_plane((0, 0, -1), 0)

    @staticmethod
    def lip(points: np.ndarray) -> tuple[float, float]:
        """Where a line at 45 degrees touches the front of the scoop below the bottom's face."""
        under = points[points[:, 1] < 0]
        y, z = under[np.argmax(under[:, 1] - under[:, 0])]
        return float(y), float(z)
