"""Versions that open to 105 degrees, by the bevel of the lid: picks.png.

  uv run hinge_picks.py       holds and all checks of hinge_flats.py, and a drawing
"""
from concurrent.futures import ProcessPoolExecutor

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt

from hinge_draw import pair, side
from hinge_flats import OUT, Check, check, overhang
from hinge_ideas import Idea
from hinge_shapes import turn
from hinge_sweep import Row, case

PICKS = {
    "G lid bevel 52.5° (even)": Idea(slot_lean=-8, insertion_angle=53, open_angle=105, bevel_shift=0),
    "H lid bevel 45°": Idea(slot_lean=-10, insertion_angle=55, open_angle=105, bevel_shift=7.5),
    "I lid bevel 40°": Idea(slot_lean=-15, insertion_angle=55, open_angle=105, bevel_shift=12.5),
    "J lid bevel 30°": Idea(slot_lean=-25, insertion_angle=55, open_angle=105, bevel_shift=22.5),
    "L lid bevel 52.5° (even)": Idea(slot_lean=60, insertion_angle=55, open_angle=105, bevel_shift=0),
}


def main() -> None:
    with ProcessPoolExecutor() as pool:
        checking = pool.map(check, PICKS.values())
        holds = pool.map(case, PICKS.values())
        found: list[tuple[Row, list[Check]]] = list(zip(holds, checking))
    fig, axes = plt.subplots(3, len(PICKS), figsize=(5 * len(PICKS), 15))
    for k, ((name, h), (r, checks)) in enumerate(zip(PICKS.items(), found)):
        under = h.open_angle - h.lid_bevel
        print(f"{name}: slot {h.slot_lean:g}, insertion {h.insertion_angle:g}, opening {h.open_angle:g}\n"
              f"   closed {r.closed:.1f}, open {r.opened:.1f}, seen {r.seen:.2f}, flats overhang {r.overhang:g} "
              f"over {h.ledge:.2f} mm, notch {r.notch:.1f}, "
              f"bevels lid {h.lid_bevel:g} bottom {under:g} deg, "
              f""
              f"ears lean over 60 deg on {overhang(h.ears, 60):.0f} mm2, over 70 on {overhang(h.ears, 70):.0f}")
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
