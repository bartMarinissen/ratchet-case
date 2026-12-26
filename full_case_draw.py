"""Pictures of the whole case, from the parts in case/full/: case.png and sections.png.

  uv run --all-groups full_case.py && uv run --all-groups full_case_draw.py
"""
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from matplotlib.axes import Axes
from manifold3d import Manifold

from full_case import OUT, Case
from hinge_behind import cut
from hinge_draw import LID, draw
from hinge_shapes import mesh, turn

BOX, LATCH, INK, TOOL = "#c9ccd3", "#7d8a99", "#1d2733", "#4a7fc1"


def render(ax: Axes, title: str, items: list[tuple[Manifold, str]], elev: float, azim: float, dots: int = 1500) -> None:
    """Parallel projection with a depth buffer, seen from azim (0: the front) and elev above."""
    e, a = np.radians(elev), np.radians(azim)
    right = np.array([np.cos(a), np.sin(a), 0])
    ahead = np.array([-np.sin(a) * np.cos(e), np.cos(a) * np.cos(e), -np.sin(e)])
    up = np.cross(right, ahead)
    light = -ahead + 0.5 * up - 0.6 * right
    light /= np.linalg.norm(light)
    view = np.array([right, up, ahead])
    parts = [(mesh(m), matplotlib.colors.to_rgb(color)) for m, color in items]
    seen = np.vstack([m.vertices @ view.T for m, _ in parts])
    low, high = seen[:, :2].min(0) - 2, seen[:, :2].max(0) + 2
    scale = dots / (high[0] - low[0])
    w, h = dots, int((high[1] - low[1]) * scale) + 1
    near, image = np.full(w * h, np.inf), np.ones((w * h, 3))
    for m, color in parts:
        normals = m.face_normals
        face = normals @ ahead < 0
        tri = (m.triangles[face] @ view.T - [*low, 0]) * [scale, scale, 1]
        shade = 0.35 + 0.65 * np.clip(normals[face] @ light, 0, 1)
        for t, s in zip(tri, shade):
            x0, y0 = np.maximum(np.ceil(t[:, :2].min(0) - 0.5), 0).astype(int)
            x1, y1 = np.floor(t[:, :2].max(0) + 0.5).astype(int)
            x, y = np.meshgrid(np.arange(x0, min(x1, w - 1) + 1), np.arange(y0, min(y1, h - 1) + 1))
            (ax_, ay, az), (bx, by, bz), (cx, cy, cz) = t
            area = (bx - ax_) * (cy - ay) - (by - ay) * (cx - ax_)
            if x.size == 0 or abs(area) < 1e-9:
                continue
            u = ((x - ax_) * (cy - ay) - (y - ay) * (cx - ax_)) / area
            v = ((bx - ax_) * (y - ay) - (by - ay) * (x - ax_)) / area
            ok = (u >= -1e-6) & (v >= -1e-6) & (u + v <= 1 + 1e-6)
            deep = (az + u * (bz - az) + v * (cz - az))[ok]
            at = (y[ok] * w + x[ok])
            front = deep < near[at]
            near[at[front]] = deep[front]
            image[at[front]] = np.array(color) * s
    ax.imshow(image.reshape(h, w, 3), origin="lower")
    ax.set_title(title, fontsize=14)
    ax.axis("off")


def pictures(c: Case, places: list[tuple[str, float]], out: Path) -> None:
    """places: a title and the x of each of the four sections."""
    opened = c.opened(c.lid, c.hinge.open_angle - 1)
    swung = c.opened(c.from_latch(turn(c.latch.latch, 20)), c.hinge.open_angle - 1)
    tools = [(t.real, TOOL) for t in c.tools]
    labels = c.labels.translate((0, 0, 0.05))       # or they are lost in the face they are flush with
    fig, axes = plt.subplots(2, 2, figsize=(22, 17))
    render(axes[0, 0], "Closed", [(c.bottom, BOX), (c.lid, LID), (c.latch_part, LATCH)], 15, 28)
    render(axes[0, 1], "Open, with the tools in", [(c.bottom, BOX), (opened, LID), (swung, LATCH), (labels, INK), *tools], 38, 20)
    render(axes[1, 0], "Bottom, with its labels engraved" if c.engraved else "Bottom and labels, as printed", [(c.bottom, BOX), (labels, INK)], 65, 0)
    render(axes[1, 1], "Lid, as printed", [(c.lid.rotate((180, 0, 0)), LID)], 65, 0)
    fig.tight_layout()
    fig.savefig(out / "case.png", dpi=80)

    fig, axes = plt.subplots(2, 2, figsize=(20, 11))
    for ax, (title, x) in zip(axes.flat, places):
        for m, color in ((c.bottom, BOX), (c.lid, LID), (c.latch_part, LATCH)):
            draw(ax, cut(m, x), color)
        for t, color in tools:
            section = cut(t, x)
            if section.area() > 0:
                draw(ax, section, color)
        ax.set_title(f"{title}, cut at x = {x:g}", fontsize=14)
        ax.set_aspect("equal")
        ax.autoscale_view()
    fig.tight_layout()
    fig.savefig(out / "sections.png", dpi=80)


def main() -> None:
    pictures(Case(), [("Middle hinge, latch", 4.5), ("3/8\" 12-point, 13 mm", -58.0),
                      ("Ratchet head, chamfered pockets", 58.0), ("Beside the hinges, round edges", 80.0)], OUT)


if __name__ == "__main__":
    main()
