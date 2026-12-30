"""Study 3 Step 4: waterfall figures (baseline -> 3a -> 3b -> 3c -> 3d).

Draws every unique configuration: delay model (2 groupings x 2 3b variants x
2 weight cases = 8) and LIF/MC (2 weight cases each = 4).  No main/secondary
choice is baked in -- pick them afterwards.
"""
import json
import pathlib

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

HERE = pathlib.Path(__file__).resolve().parent
ROOT = HERE.parent
R = ROOT / "results"
FIGS = ROOT / "figs"

STAGES = ["baseline", "3a", "3b", "3c", "3d", "3e"]
STAGE_LABEL = {"baseline": "baseline", "3a": "after 3a", "3b": "after 3b",
               "3c": "after 3c", "3d": "after 3d", "3e": "after 3e"}


def get_stage(rec, label, variant):
    if label == "baseline":
        return rec["baseline"]
    if label == "3a":
        return rec["a3"]
    if label == "3b":
        return rec["b3"][variant]
    if label == "3c":
        return rec["c3"][variant]
    if label == "3d":
        return rec["d3"][variant]
    if label == "3e":
        return rec["e3"][variant]
    raise KeyError(label)


def plot_one(rec, variant, title, path):
    vals = [get_stage(rec, s, variant)["total_uJ"] for s in STAGES]
    fig, ax = plt.subplots(figsize=(6.4, 4.0))
    prev = 0.0
    for i, (s, v) in enumerate(zip(STAGES, vals)):
        if i == 0:
            lo, hi, col = 0.0, v, "#4c78a8"
        else:
            lo, hi = min(prev, v), max(prev, v)
            col = "#54a24b" if v < prev else "#e45756"
        ax.bar(i, hi - lo, bottom=lo, color=col, width=0.62, zorder=3)
        ax.text(i, hi + max(vals) * 0.015, f"{v:.2f}", ha="center", va="bottom",
                fontsize=9)
        if i > 0:
            d = v - prev
            ax.text(i, lo - max(vals) * 0.05, f"{d:+.2f}", ha="center",
                    va="top", fontsize=8,
                    color="#1a7f37" if d < 0 else "#b3261e")
        prev = v
    ax.plot(range(len(STAGES)), vals, marker="o", color="black", lw=1,
            zorder=4, markersize=3)
    ax.set_xticks(range(len(STAGES)))
    ax.set_xticklabels([STAGE_LABEL[s] for s in STAGES], fontsize=9)
    ax.set_ylabel("energy per inference (uJ)")
    ax.set_ylim(0, max(vals) * 1.22)
    ax.set_title(title, fontsize=9)
    ax.grid(axis="y", alpha=0.3, zorder=0)
    fig.tight_layout()
    fig.savefig(path, dpi=150)
    plt.close(fig)


def main():
    stages = json.loads((R / "study3_stages.json").read_text(encoding="utf-8"))
    FIGS.mkdir(parents=True, exist_ok=True)
    n = 0
    for key, rec in stages.items():
        if key.startswith("_"):
            continue
        model = rec["baseline"]["model"]
        grouping = rec["baseline"]["grouping"]
        wcase = rec["baseline"]["weight_case"]
        if model != "delay_model_B2bit":
            if grouping != "target_group":
                continue
            variants = ["ws"]
        else:
            variants = ["ws", "wsd"]
        for variant in variants:
            fname = (f"{model}__{grouping}__3b-{variant}__weights-{wcase}.png")
            title = (f"{model} | {grouping} | 3b {variant} | weights {wcase}")
            is_main = (grouping == "target_group" and
                       ((model == "delay_model_B2bit" and variant == "wsd") or
                        (model != "delay_model_B2bit" and variant == "ws")))
            sub = FIGS / ("main" if is_main else "appendix")
            sub.mkdir(parents=True, exist_ok=True)
            plot_one(rec, variant, title, sub / fname)
            n += 1
            print("wrote", sub / fname)
    print("total figures:", n)


if __name__ == "__main__":
    main()
