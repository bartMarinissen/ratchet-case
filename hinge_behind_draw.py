"""Drawings of the hinge that sticks out behind: axis_out.png, closed.png and overhang.png.

  uv run hinge_behind_draw.py
"""
from typing import Any

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from manifold3d import Manifold

from hinge_behind import OUT, Behind, cut
from hinge_draw import BOTTOM, LID, pair
from hinge_shapes import mesh, turn

CASES = [Behind(axis_out=0), Behind(), Behind(axis_out=2)]


def sections(ax: Any, h: Behind, angle: float, out: float, title: str) -> None:
    x = h.x_ear + 0.03
    pair(ax, cut(h.bottom, x), cut(h.along_slot(turn(h.lid, angle), out), x))
    ax.set_aspect("equal")
    ax.set_xlim(min(h.front, h.wall_y - 8) - 1, max(-h.front + 1, 14 if angle else 6))
    ax.set_ylim(-h.bottom_height - 1, h.lid_height + 3)
    ax.set_title(title, fontsize=13)
    ax.axis("off")


def render(ax: Any, parts: list[tuple[Manifold, Any]], around: float, above: float, span: float,
           centre: tuple[float, float, float], title: str, size: int = 1000) -> None:
    """Seen from behind, `span` mm across; each pixel shows the nearest face.

    A part's colour is one for all of it, or a function from its mesh to one per face."""
    a, e = np.radians(around), np.radians(above)
    right = np.array([-np.cos(a), np.sin(a), 0])
    view = np.array([np.sin(a) * np.cos(e), np.cos(a) * np.cos(e), np.sin(e)])     # towards the viewer
    up = np.cross(view, right)
    image, depth = np.ones((size, size, 3)), np.full((size, size), -np.inf)
    scale = size / span
    for m, colour in parts:
        t = mesh(m)
        normals = t.face_normals
        rgb = colour(t) if callable(colour) else np.tile(matplotlib.colors.to_rgb(colour), (len(normals), 1))
        light = 0.4 + 0.7 * np.clip(normals @ (np.array([0.1, 0.6, 0.79]) if above >= 0 else view), 0, 1)
        for tri, normal, face in zip(t.triangles - np.array(centre), normals, np.clip(rgb * light[:, None], 0, 1)):
            if normal @ view <= 1e-6:
                continue
            p = np.c_[tri @ right, -(tri @ up)] * scale + size / 2
            lo, hi = np.maximum(np.floor(p.min(0)), 0).astype(int), np.minimum(np.ceil(p.max(0)), size - 1).astype(int)
            if (hi < lo).any():
                continue
            gx, gy = np.meshgrid(np.arange(lo[0], hi[0] + 1), np.arange(lo[1], hi[1] + 1))
            (x0, y0), (x1, y1), (x2, y2) = p
            area = (x1 - x0) * (y2 - y0) - (x2 - x0) * (y1 - y0)
            if abs(area) < 1e-9:
                continue
            w1 = ((gx - x0) * (y2 - y0) - (x2 - x0) * (gy - y0)) / area
            w2 = ((x1 - x0) * (gy - y0) - (gx - x0) * (y1 - y0)) / area
            d = (1 - w1 - w2) * (tri[0] @ view) + w1 * (tri[1] @ view) + w2 * (tri[2] @ view)
            part = (slice(lo[1], hi[1] + 1), slice(lo[0], hi[0] + 1))
            near = (w1 >= -1e-6) & (w2 >= -1e-6) & (w1 + w2 <= 1 + 1e-6) & (d > depth[part])
            depth[part][near] = d[near]
            image[part][near] = face
    ax.imshow(image)
    ax.axis("off")
    ax.set_title(title, fontsize=13)


def from_behind(ax: Any, h: Behind, size: int = 700) -> None:
    """Closed, from behind and above. Also used by the drawings of the latch."""
    render(ax, [(h.bottom, BOTTOM), (h.lid, LID)], 28, 25, 30, (0, h.wall_y - 4, 0), "closed, from behind", size)


STEEP = matplotlib.colormaps["YlOrRd"]


def by_overhang(t: Any) -> Any:
    """Grey up to 45 degrees from vertical, then yellow to dark red for level undersides."""
    lean = np.degrees(np.arcsin(np.clip(-t.face_normals[:, 2], -1, 1)))
    lean[t.triangles_center[:, 2] < t.bounds[0, 2] + 0.01] = 0      # on the bed
    out = STEEP(np.clip((lean - 45) / 45, 0, 1) * 0.8 + 0.2)[:, :3]
    out[lean <= 46] = matplotlib.colors.to_rgb("#aab2bb")
    return out


def overhangs() -> None:
    fig, grid = plt.subplots(2, 3, figsize=(17, 11.5))
    for row, h in zip(grid, (Behind(axis_out=0), Behind())):
        name = f"axis {h.axis_out:g} mm out: "
        lid = h.lid.rotate((180, 0, 0))         # as printed; its rear is now at the front
        lid = lid.rotate((0, 0, 180))
        render(row[0], [(lid, by_overhang)], 40, -42, 17, (0, 0, 0), name + "lid as printed, from below")
        ear = h.bottom.trim_by_plane((1, 0, 0), h.x_ear + 0.001)
        render(row[1], [(ear, by_overhang)], -70, -42, 12, (h.x_ear, 0, 0), "bottom, cut open to show the slot in the ear")
        render(row[2], [(h.bottom, by_overhang)], 40, -42, 22, (0, 0, 0), "bottom, from below")
    bar = fig.colorbar(matplotlib.cm.ScalarMappable(matplotlib.colors.Normalize(45, 90),
                       matplotlib.colors.ListedColormap(STEEP(np.linspace(0.2, 1, 100)))), ax=grid, shrink=0.7, pad=0.02)
    bar.set_label("overhang, degrees from vertical (grey: 45 or less)", fontsize=12)
    fig.savefig(OUT / "overhang.png", dpi=100, bbox_inches="tight")


def main() -> None:
    OUT.mkdir(parents=True, exist_ok=True)
    fig, grid = plt.subplots(3, len(CASES), figsize=(11, 14))
    for (over, middle, under), h in zip(grid.T, CASES):
        sections(over, h, 0, 0, f"axis {h.axis_out:g} mm out\nsticks out {h.stick_out:.1f} mm")
        sections(under, h, h.open_angle, 0, "")
        sections(middle, h, h.insertion_angle, 4.5, f"going in at {h.insertion_angle:g}°")
        for ax, top in ((over, 13), (middle, 19), (under, 5)):
            ax.set_xlim(-14, 19)
            ax.set_ylim(top - 33, top)
    fig.tight_layout()
    fig.savefig(OUT / "axis_out.png", dpi=90)

    h = Behind()
    fig, row = plt.subplots(1, 3, figsize=(18, 6.6))
    for ax, around, above, span, title in ((row[0], 30, 25, 44, "from behind and above"),
                                           (row[1], 90, 0, 44, "from the side"),
                                           (row[2], 20, 40, 21, "close up, from higher")):
        middle = (h.lid_height - h.bottom_height) / 2 if span > 25 else 0     # close up: the axis
        render(ax, [(h.bottom, BOTTOM), (h.lid, LID)], around, above, span, (0, h.wall_y - 4, middle), title, 1300)
    fig.suptitle("Axis 1 mm behind the wall, closed", fontsize=16)
    fig.tight_layout(rect=(0, 0, 1, 0.97))
    fig.savefig(OUT / "closed.png", dpi=110)
    overhangs()


if __name__ == "__main__":
    main()
