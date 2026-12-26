"""One picture for the README."""
from __future__ import annotations

from pathlib import Path


def draw(s: dict, path: Path) -> None:
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    ink, soft, teal, clay = "#22302f", "#5f6f6d", "#1f7a78", "#c0562b"
    d, w = s["drops"], s["watch"]
    fig, (a, b) = plt.subplots(1, 2, figsize=(11, 3.9), dpi=150, gridspec_kw={"width_ratios": [1, 1.25], "wspace": 0.75})
    for ax, names, values, colors, title in (
        (a, ["The whole shelf fell", "One product to blame"], [d["shelf"], d["one"]], [teal, clay], f"{d['judged']} shops whose sales fell"),
        (b, [s["rules"][k] for k in w["rules"]], [100 * v["share"] for v in w["rules"].values()], [teal, "#9db5b2", "#9db5b2"], "Visits that were needed, by how you choose"),
    ):
        y = range(len(names))
        ax.barh(y, values, color=colors, height=0.5)
        for i, v in enumerate(values):
            ax.text(v + max(values) * 0.02, i, f"{v:.0f}" + ("%" if ax is b else ""), va="center", fontsize=13, fontweight="bold", color=ink)
        ax.set_yticks(y, names, fontsize=11, color=ink)
        ax.invert_yaxis()
        ax.set_xlim(0, max(values) * 1.18)
        ax.set_xticks([])
        ax.tick_params(length=0)
        for side in ax.spines.values():
            side.set_visible(False)
        ax.set_title(title, loc="left", fontsize=12.5, fontweight="bold", color=ink, pad=12)
    x = 100 * w["any"]
    b.axvline(x, color=ink, lw=1.2, ls=(0, (4, 3)))
    b.text(x, 2.62, f"any client: {x:.0f}%", ha="center", va="top", fontsize=10, color=soft)
    fig.savefig(path, facecolor="white", bbox_inches="tight", pad_inches=0.25)
    plt.close(fig)
