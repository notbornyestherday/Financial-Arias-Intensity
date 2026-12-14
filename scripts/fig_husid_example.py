"""Method figure: one simulated day's Husid curve with D5-95, D5-75 and W50 marked.

Uses the project's own simulator (src/fai/sim.py) and Husid functions (src/fai/husid.py),
so no market data is read. The day is a steady grind with one 20-minute burst at five
times the background volatility starting at 13:00. The curve is drawn from the
simulator's oracle signal (efficient returns divided by the true intraday profile), i.e.
what a perfect deseasonalizer would measure.

    python scripts/fig_husid_example.py      ->  paper/figures/husid_example.png
"""

from __future__ import annotations

from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402

from fai import config  # noqa: E402
from fai.husid import crossing_time, husid_curve, shortest_window_bounds  # noqa: E402
from fai.sim import Burst, simulate_day  # noqa: E402

SEED = 20261214
OUT = Path(__file__).resolve().parents[1] / "paper" / "figures" / "husid_example.png"
BLUE, ORANGE, GREY = "#2a78d6", "#eb6834", "#666666"


def clock(u: float) -> str:
    total = 9 * 60 + 30 + u
    return f"{int(total // 60)}:{int(total % 60):02d}"


def main() -> None:
    rng = np.random.default_rng(SEED)
    burst = Burst(start=210, length=20, mult=5.0)  # 13:00-13:20
    _, truth = simulate_day(rng, bursts=(burst,))
    e = truth.oracle_z ** 2
    H = husid_curve(e)
    u = np.arange(H.size)

    t5 = crossing_time(H, config.HUSID_LO)
    t75 = crossing_time(H, config.HUSID_MID)
    t95 = crossing_time(H, config.HUSID_HI)
    w_start, w_end, w_len = shortest_window_bounds(e)

    fig, ax = plt.subplots(figsize=(8.0, 4.6), dpi=160)
    ax.axvspan(w_start, w_end, color=BLUE, alpha=0.15, lw=0)
    ax.plot(u, H, color=BLUE, lw=2.2)

    for t, p in ((t5, 0.05), (t75, 0.75), (t95, 0.95)):
        ax.plot([t, t], [0, p], color=GREY, lw=0.8, ls=":")
        ax.plot([0, t], [p, p], color=GREY, lw=0.8, ls=":")

    def bracket(y, a, b, label, color, xlabel):
        ax.annotate("", xy=(a, y), xytext=(b, y),
                    arrowprops=dict(arrowstyle="<->", color=color, lw=1.2))
        ax.text(xlabel, y + 0.025, label, ha="center", va="bottom", fontsize=9, color=color)

    bracket(1.06, t5, t95, f"D5-95 = {t95 - t5:.0f} min", GREY, (t5 + w_start) / 2)
    bracket(0.84, t5, t75, f"D5-75 = {t75 - t5:.0f} min", ORANGE, (t5 + w_start) / 2)
    ax.annotate(f"W50 = {w_len:.0f} min\n(shortest window\nholding half the energy)",
                xy=(w_start, 0.55), xytext=(w_start - 95, 0.50), ha="center", va="center",
                fontsize=9, color=BLUE,
                arrowprops=dict(arrowstyle="->", color=BLUE, lw=1.0))

    ticks = np.arange(0, 391, 60)
    ax.set_xticks(ticks, [clock(t) for t in ticks])
    ax.set_yticks([0.05, 0.25, 0.5, 0.75, 0.95],
                  ["5%", "25%", "50%", "75%", "95%"])
    ax.set_xlim(0, 390)
    ax.set_ylim(0, 1.16)
    ax.set_ylabel("share of the day's energy")
    ax.set_title("A simulated day: steady background plus a 20-minute burst at 13:00",
                 loc="left", fontsize=10, fontweight="bold")
    for side in ("top", "right"):
        ax.spines[side].set_visible(False)
    ax.grid(axis="y", color="#e6e6e6", lw=0.6)
    fig.tight_layout()
    OUT.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(OUT)
    print(f"t5 {t5:.1f}, t75 {t75:.1f}, t95 {t95:.1f}, "
          f"D5-95 {t95 - t5:.1f}, D5-75 {t75 - t5:.1f}, W50 {w_len:.1f} "
          f"({clock(w_start)}-{clock(w_end)})  ->  {OUT}")


if __name__ == "__main__":
    main()
