"""Drawing of the latch with its teeth and catch: catch.png.

  uv run latch_catch_draw.py
"""
import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt

from hinge_behind import cut
from hinge_draw import LID, draw
from latch_catch import OUT, CatchLatch
from latch_flex_draw import view

BOX, LATCH = "#c9ccd3", "#7d8a99"


def main() -> None:
    l = CatchLatch()
    fig = plt.figure(figsize=(24, 9))
    grid = fig.add_gridspec(1, 4, width_ratios=(2, 0.9, 1.1, 1.6), left=0.01, right=0.99, top=0.92, bottom=0.02)
    front, side = fig.add_subplot(grid[0]), fig.add_subplot(grid[1])
    y = l.front + 0.1
    for m, color in ((l.bottom, BOX), (l.lid, LID), (l.latch, LATCH)):
        draw(front, m.rotate((90, 0, 0)).slice(y).mirror((0, 1)), color)
        draw(side, cut(m, 0.01), color)
    front.set_title("Closed, just behind the front", fontsize=14)
    side.set_title("Cut through the middle", fontsize=14)
    close = fig.add_subplot(grid[2])
    x = l.width / 2 - 1
    tooth, body = cut(l.bottom, x), cut(l.latch, x)
    draw(close, body, LATCH)
    draw(close, tooth, BOX)
    draw(close, tooth ^ body, "#d62828")
    close.set(xlim=(-4.6, 1.6), ylim=(l.tooth_z - 3.4, l.tooth_z + 2.6))
    close.set_title("A tooth in its notch, cut 1 mm in from the side:\nred is the overlap that pulls the lid down", fontsize=14)
    for ax in (front, side, close):
        ax.set_aspect("equal")
        if ax is not close:
            ax.autoscale_view()
        ax.axis("off")
    view(fig.add_subplot(grid[3]), "The latch, from the front", 0.54, l.latch.rotate((0, 0, 180)).translate((0, 0, 11)))
    fig.savefig(OUT / "catch.png", dpi=80)


if __name__ == "__main__":
    main()
