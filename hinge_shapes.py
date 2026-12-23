"""Basic shapes for the hinge scripts.

Hinge frame: X along the axis, Y to the rear, Z up; origin on the axis, which lies
in the plane where bottom and lid meet.
"""
from pathlib import Path

import numpy as np
import trimesh
from manifold3d import CrossSection, Manifold


def both(m: Manifold) -> Manifold:
    """m and its mirror image at the other end of the hinge."""
    return m + m.mirror((1, 0, 0))


def outline(points: list[tuple[float, float]]) -> CrossSection:
    section = CrossSection([points])
    assert section.area() > 0, "outline must run counterclockwise"
    return section


def along_x(yz: list[tuple[float, float]], x0: float, x1: float) -> Manifold:
    return outline(yz).extrude(x1 - x0).rotate((90, 0, 90)).translate((x0, 0, 0))


def rod(r: float, x0: float, x1: float) -> Manifold:
    return Manifold.cylinder(x1 - x0, r, r, 96).rotate((0, 90, 0)).translate((x0, 0, 0))


def box(x0: float, x1: float, y0: float, y1: float, z0: float, z1: float) -> Manifold:
    return Manifold.cube((x1 - x0, y1 - y0, z1 - z0)).translate((x0, y0, z0))


def turn(m: Manifold, deg: float) -> Manifold:
    """Open by deg: the lid swings up and to the rear."""
    return m.rotate((-deg, 0, 0))


def go(m: Manifold, dist: float, angle: float) -> Manifold:
    """Move in the YZ plane; angle 0 is to the rear, 90 is up."""
    a = np.radians(angle)
    return m.translate((0, dist * np.cos(a), dist * np.sin(a)))


def mesh(m: Manifold) -> trimesh.Trimesh:
    raw = m.to_mesh()
    return trimesh.Trimesh(raw.vert_properties[:, :3], raw.tri_verts, process=False)


def export(m: Manifold, path: Path) -> None:
    """Write an STL that stands on the bed."""
    mesh(m.translate((0, 0, -m.bounding_box()[2]))).export(path)


def across_slot(uv: list[tuple[float, float]], x0: float, x1: float, way: float) -> Manifold:
    """Solid from x0 to x1; outline drawn along (u) and across (v) a slot that points this way."""
    return along_x(uv, x0, x1).rotate((way, 0, 0))
