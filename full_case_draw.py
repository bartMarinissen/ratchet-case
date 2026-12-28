"""Pictures of the whole case, from the parts in case/full/: case.png, sections.png and seam.png.

  uv run --all-groups full_case.py && uv run --all-groups full_case_draw.py
"""
from typing import Any

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from matplotlib.axes import Axes
from matplotlib.patches import PathPatch
from matplotlib.path import Path
from manifold3d import CrossSection, Manifold, OpType

from full_case import OUT, Case, rect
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


def seam(c: Case) -> None:
    """Where lid and bottom meet: seen from above, and cut in four places."""
    def outlines(ax: Axes, s: CrossSection, **look: Any) -> None:
        rings = [np.vstack([p, p[:1]]) for p in map(np.asarray, s.to_polygons())]
        if rings:       # as one path, so that holes stay open
            ax.add_patch(PathPatch(Path.make_compound_path(*map(Path, rings)), **({"ec": "none"} | look)))
    half, back, voids = c.length / 2, c.depth, CrossSection.batch_boolean(
        [t.void.slice(0.0) for t in c.tools] + [c.finger_cut.slice(0.0)], OpType.Add)
    fig = plt.figure(figsize=(18, 14))
    grid = fig.add_gridspec(2, 4, height_ratios=[1.75, 1], hspace=0.12, wspace=0.12)
    ax = fig.add_subplot(grid[0, :])
    outlines(ax, c.bottom.project(), fc="#aeb3bd", ec=INK, lw=0.8)
    outlines(ax, (c.bottom + c.labels).slice(-0.001), fc="#e4e6ea")
    outlines(ax, voids, fc="#8d95a3")
    hinges = [rect(x - c.hinge.x_end, x + c.hinge.x_end, c.axis_y - 5, back) for x in c.hinge_xs]
    outlines(ax, c.lid.slice(-0.05) ^ c.skirt, fc=LID)
    outlines(ax, c.pads(), fc="#b3261e")
    if c.back_seam == 0:
        outlines(ax, (c.back ^ c.bottom.slice(-0.001)) - CrossSection.batch_boolean(hinges, OpType.Add), fc="#b3261e")
    outlines(ax, c.labels.slice(-0.1), fc=INK)
    ax.set_title(f"Bottom, from above, {c.length:.1f} x {c.depth:.1f} mm. Orange: the lid's rim hangs over the ledge; red: the lid rests on the bottom",
                 fontsize=15, loc="left")
    y_side = next(t for t in c.tools if t.name == "15mm socket").void.bounding_box()
    y0 = (y_side[1] + y_side[4]) / 2
    places = [("A", "Side, at the 15 mm socket", (-half, y0), (-half - 1, -half + 8), True),
              ("B", "Front", (80, 0), (-1, 8), False),
              ("C", "Front, pad beside the latch", (c.latch.width / 2 + 2, 0), (-1, 8), False),
              ("D", "Back, between the hinges", (60, back - 4), (back - 8.5, back + 0.5), False)]
    for i, (name, title, (x, y), (low, high), side) in enumerate(places):
        ax.annotate(name, (x, y), (x - 9 * side, y + (0 if side else 9 if y > 20 else -9)), fontsize=17, weight="bold",
                    ha="center", va="center", arrowprops={"arrowstyle": "-", "lw": 1.4})
        one = fig.add_subplot(grid[1, i])
        for m, color in ((c.bottom, BOX), (c.lid, LID)):
            section = cut(m.rotate((0, 0, 90)), -y) if side else cut(m, x)
            draw(one, section, color)
        one.set(xlim=(low, high), ylim=(-4.5, 4.5), aspect="equal")
        one.set_title(f"{name}. {title}", fontsize=14)
    ax.set(xlim=(-half - 13, half + 4), ylim=(-13, back + 9), aspect="equal")
    ax.axis("off")
    fig.savefig(OUT / "seam.png", dpi=80, bbox_inches="tight")


def main() -> None:
    c = Case()
    seam(c)
    opened = c.opened(c.lid, c.hinge.open_angle - 1)
    swung = c.opened(c.from_latch(turn(c.latch.latch, 20)), c.hinge.open_angle - 1)
    tools = [(t.real, TOOL) for t in c.tools]
    fig, axes = plt.subplots(2, 2, figsize=(22, 17))
    render(axes[0, 0], "Closed", [(c.bottom, BOX), (c.lid, LID), (c.latch_part, LATCH)], 15, 28)
    render(axes[0, 1], "Open, with the tools in", [(c.bottom, BOX), (opened, LID), (swung, LATCH), (c.labels, INK), *tools], 38, 20)
    render(axes[1, 0], "Bottom and labels, as printed", [(c.bottom, BOX), (c.labels, INK)], 65, 0)
    render(axes[1, 1], "Lid, as printed", [(c.lid.rotate((180, 0, 0)), LID)], 65, 0)
    fig.tight_layout()
    fig.savefig(OUT / "case.png", dpi=80)

    places = [("Middle hinge, latch", 4.5), ("3/8\" 12-point, 13 mm", -58.0), ("Ratchet head, chamfered pockets", 58.0), ("Beside the hinges, round edges", 80.0)]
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
    fig.savefig(OUT / "sections.png", dpi=80)


if __name__ == "__main__":
    main()
