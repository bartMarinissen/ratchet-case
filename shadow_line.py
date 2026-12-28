"""Air between lid and bottom, and a shadow line around the front and the sides.

The lid has a rim, thin at its end, that reaches down in front of a ledge around the bottom and ends just above it.
The halves only touch at two pads beside the latch, along the rear bevel, and at the hinges. In the lid, walls remain
around the hinges and along the rear bevel. The one along the bevel lies on the bottom, so that no gap shows from
behind; the others end just above it.

Rim and ledge end just before that wall, so that their ends do not show from behind either. They could not go past the
hinges' axis: what is behind it goes down when the lid opens.

Coordinates as in full_case.py.
"""
from dataclasses import dataclass
from typing import TYPE_CHECKING

from manifold3d import CrossSection, Manifold, OpType

from hinge_shapes import both, box

if TYPE_CHECKING:
    from full_case import Case


@dataclass(frozen=True)
class ShadowLine:
    """Settings in mm."""
    air: float = 2.5            # between the bottom's face and the lid's
    ledge: float = 1.2          # its width
    rim: float = 0.8            # thickness of the rim's end
    root: float = 0.2           # from here on, above the bottom's face, it widens at 45 degrees up to the lid's face
    drop: float = 1.7           # from the bottom's face to the ledge
    line: float = 0.5           # height of the shadow line, between rim and ledge
    near: float = 0.5           # room under the walls that remain in the lid around the hinges
    back: float = 0.0           # the same under the wall along the rear bevel: none, or the gap shows from behind
    behind: float = 1.5         # thickness of those walls
    pad: float = 9.0            # width of the pads
    pad_end: float = 7.0        # from the front to their rear: the label of 11 mm is behind it

    @staticmethod
    def inside(c: "Case", inset: float, z0: float, z1: float) -> Manifold:
        """The outline of the case, this much smaller all around."""
        flat = CrossSection.square((c.length - 2 * c.corner, c.depth - 2 * c.corner)).offset(c.corner - inset, quality=128)
        return flat.extrude(z1 - z0).translate((c.corner - c.length / 2, c.corner, z0))

    def around(self, c: "Case", rear: float) -> Manifold:
        """Where rim and ledge run: up to rear in y, and not at the latch."""
        return both(box(c.latch.width / 2, c.length / 2 + 1, -1, rear, -9, 9))

    def lid(self, c: "Case", lid: Manifold) -> Manifold:
        x, h, far = c.length / 2 + 1, c.hinge, c.depth + 1
        w, deep = c.latch.width / 2, c.latch_deep
        # The front of the hinges' recesses.
        front = c.axis_y - h.radius - h.radial_gap
        wide = h.x_end + self.behind
        keep = [both(box(w, w + self.pad, -1, self.pad_end, 0, self.air)),
                box(-x, x, c.axis_y - self.behind, far, self.back, self.air),
                *(box(at - wide, at + wide, front - self.behind, far, self.near, self.air) for at in c.hinge_xs)]
        # The parts of hinges and latch in their recesses stay as they are.
        keep += [box(at - h.x_end, at + h.x_end, front, far, -9, self.air) for at in c.hinge_xs]
        keep.append(box(-w, w, -1, deep, -9, self.air))
        out = lid - (box(-x, x, -1, far, -9, self.air) - Manifold.batch_boolean(keep, OpType.Add))
        most = self.rim + self.air - self.root
        hollow = self.inside(c, self.rim, -9, self.root) + Manifold.batch_hull(
            [self.inside(c, self.rim, self.root - 0.01, self.root), self.inside(c, most, self.air, self.air + 0.01)])
        rim = self.inside(c, 0, self.line - self.drop, self.air) - hollow
        # At the rear wall it goes no lower than that wall does.
        low = box(-x, x, c.axis_y - self.behind - (self.ledge - self.rim), far, -9, self.back)
        return out + ((rim ^ self.around(c, c.axis_y)) - low)

    def bottom(self, c: "Case", bottom: Manifold) -> Manifold:
        ledge = self.inside(c, -1, -self.drop, 1) - self.inside(c, self.ledge, -9, 9)
        return bottom - (ledge ^ self.around(c, c.axis_y - self.behind))
