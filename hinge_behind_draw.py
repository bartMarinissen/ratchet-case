"""Drawings of the hinge that sticks out behind: axis_out.png, closed.png and stop.png.

  uv run hinge_behind_draw.py
"""
from typing import Any

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

from hinge_behind import OUT, Behind, cut, pulled
from hinge_draw import BOTTOM, LID, pair
from hinge_shapes import mesh, turn

CASES = [Behind(axis_out=0), Behind(axis_out=0.1, bump=0.2), Behind(), Behind(axis_out=2)]


def sections(ax: Any, h: Behind, angle: float, out: float, title: str) -> None:
    x = h.x_ear + 0.03
    pair(ax, cut(h.bottom, x), cut(h.along_slot(turn(h.lid, angle), out), x))
    ax.set_aspect("equal")
    ax.set_xlim(min(h.front, h.wall_y - 8) - 1, max(-h.front + 1, 14 if angle else 6))
    ax.set_ylim(-h.bottom_height - 1, h.lid_height + 3)
    ax.set_title(title, fontsize=13)
    ax.axis("off")


def from_behind(ax: Any, h: Behind, size: int = 700, around: float = 28, above: float = 25, span: float = 30,
                title: str = "closed, from behind") -> None:
    """Closed, seen from behind, `span` mm across; each pixel shows the nearest face."""
    a, e = np.radians(around), np.radians(above)
    right = np.array([-np.cos(a), np.sin(a), 0])
    view = np.array([np.sin(a) * np.cos(e), np.cos(a) * np.cos(e), np.sin(e)])     # towards the viewer
    up = np.cross(view, right)
    image, depth = np.ones((size, size, 3)), np.full((size, size), -np.inf)
    scale = size / span
    middle = (h.lid_height - h.bottom_height) / 2 if span > 25 else 0     # close up: the axis
    for m, colour in ((h.bottom, BOTTOM), (h.lid, LID)):
        t = mesh(m)
        rgb = np.array(matplotlib.colors.to_rgb(colour))
        light = 0.4 + 0.7 * np.clip(t.face_normals @ np.array([0.1, 0.6, 0.79]), 0, 1)
        for tri, normal, bright in zip(t.triangles, t.face_normals, light):
            if normal @ view <= 1e-6:
                continue
            tri = tri - np.array([0, h.wall_y - 4, middle])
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
            image[part][near] = np.clip(rgb * bright, 0, 1)
    ax.imshow(image)
    ax.axis("off")
    ax.set_title(title, fontsize=13)


def main() -> None:
    OUT.mkdir(parents=True, exist_ok=True)
    fig, grid = plt.subplots(3, len(CASES), figsize=(14.5, 14))
    for (over, middle, under), h in zip(grid.T, CASES):
        sections(over, h, 0, 0, f"axis {h.axis_out:g} mm out{', bump' if h.bump else ''}\nsticks out {h.stick_out:.1f} mm")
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
        from_behind(ax, h, 1300, around, above, span, title)
    fig.suptitle("Axis 1 mm behind the wall, closed", fontsize=16)
    fig.tight_layout(rect=(0, 0, 1, 0.97))
    fig.savefig(OUT / "closed.png", dpi=110)

    fig, row = plt.subplots(1, 4, figsize=(17, 6))
    for ax, (h, past) in zip(row, ((CASES[0], 0.0), (CASES[0], 1.5), (CASES[1], 0.0), (CASES[1], 1.5))):
        drag, at = pulled(h, past) if past else (0.0, 0.0)
        pair(ax, cut(h.bottom, h.x_ear + 1), cut(turn(h.lid, 180 + past), h.x_ear + 1).translate((drag, 0)))
        ax.set_aspect("equal")
        ax.set_xlim(-4, 5)
        ax.set_ylim(-13, 1)
        ax.axis("off")
        kind = f"axis {h.axis_out:g} mm out" + (f", {h.bump:g} mm bump" if h.bump else "")
        ax.set_title(f"{kind}\n" + (f"forced {past:g}° too far: turns on a point\n{at:.1f} mm below the axis" if past else "180°\n"), fontsize=13)
    fig.tight_layout()
    fig.savefig(OUT / "stop.png", dpi=100)


if __name__ == "__main__":
    main()
