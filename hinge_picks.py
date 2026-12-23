"""The most promising versions from hinge_sweep.py and hinge_ideas.py: picks.png.

  uv run hinge_picks.py       holds and all checks of hinge_flats.py, and a drawing
"""
from concurrent.futures import ProcessPoolExecutor

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt

from hinge_draw import pair, side
from hinge_flats import OUT, Check, check
from hinge_ideas import Idea
from hinge_shapes import turn
from hinge_sweep import Row, case

PICKS = {
    "A earlier proposal": Idea(slot_lean=-7, insertion_angle=52, open_angle=110),
    "B narrower": Idea(slot_lean=-12, insertion_angle=57, open_angle=110, slot_share=0.38),
    "C as B, opens 120": Idea(slot_lean=-11, insertion_angle=56, open_angle=120, slot_share=0.38, bevel_shift=5),
    "D forward": Idea(slot_lean=45, insertion_angle=75, open_angle=120, slot_share=0.38, bevel_shift=-2),
    "E further forward": Idea(slot_lean=50, insertion_angle=80, open_angle=120, slot_share=0.38, bevel_shift=-6),
    "F as E, opens 110": Idea(slot_lean=50, insertion_angle=80, open_angle=110, slot_share=0.38, bevel_shift=-11),
}


def main() -> None:
    with ProcessPoolExecutor() as pool:
        checking = pool.map(check, PICKS.values())
        holds = pool.map(case, PICKS.values())
        found: list[tuple[Row, list[Check]]] = list(zip(holds, checking))
    fig, axes = plt.subplots(3, len(PICKS), figsize=(4.2 * len(PICKS), 14))
    for k, ((name, h), (r, checks)) in enumerate(zip(PICKS.items(), found)):
        under = h.open_angle - h.lid_bevel
        print(f"{name}: slot {h.slot_lean:g}, insertion {h.insertion_angle:g}, opening {h.open_angle:g}\n"
              f"   closed {r.closed:.1f}, open {r.opened:.1f}, seen {r.seen:.2f}, flats overhang {r.overhang:g} "
              f"over {h.ledge:.2f} mm, notch {r.notch:.1f}, "
              f"bevels lid {h.lid_bevel:g} bottom {under:g} deg, "
              f"cone {2 * h.slot_share * h.hollow_r:.1f} mm thick")
        for c in checks:
            if not c.ok:
                print(f"   {'warn' if c.ok is None else 'FAIL'} {c.what}: {c.detail}")
        x = h.x_ear + 0.03
        for ax, angle, out in zip(axes[:, k], (0.0, h.insertion_angle, h.open_angle - 0.5), (0.0, 0.9 * h.radius, 0.0)):
            pair(ax, side(h.bottom, x), side(h.along_slot(turn(h.lid, angle), out), x))
            ax.set_xlim(-9.5, 13)
            ax.set_ylim(-9, 14.5)
            ax.set_aspect("equal")
            ax.axis("off")
        lean = f"{abs(h.slot_lean):g}° {'forward' if h.slot_lean > 0 else 'backward'}"
        axes[0, k].set_title(f"{name}\nslot {lean}\nhold closed {r.closed:.1f}, open {r.opened:.1f} mm\n\nclosed", fontsize=14)
        axes[1, k].set_title(f"going in at {h.insertion_angle:g}°", fontsize=14)
        axes[2, k].set_title(f"fully open, {h.open_angle:g}°", fontsize=14)
    fig.tight_layout()
    fig.savefig(OUT / "picks.png", dpi=62)


if __name__ == "__main__":
    main()
