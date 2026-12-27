"""Study 3 Step 4: the table with each energy term (all configurations, flat).

Reads results/study3_stages.json and writes
  results/study3_energy_terms.csv        (one row per model/config/stage)
  results/study3_energy_terms.md         (same, markdown)
No configuration is marked as main: every grouping / 3b variant / weight case
appears as its own rows.
"""
import csv
import json
import pathlib

HERE = pathlib.Path(__file__).resolve().parent
ROOT = HERE.parent
R = ROOT / "results"

TERMS = ["synaptic_uJ", "neuron_uJ", "state_uJ", "delay_read_uJ",
         "window_read_uJ", "weight_read_uJ", "leak_uJ", "comm_uJ", "total_uJ"]
STAGES = ["baseline", "3a", "3b", "3c", "3d"]


def stage_rows(rec):
    """Yield (stage, variant, record)."""
    yield "baseline", "-", rec["baseline"]
    yield "3a", "-", rec["a3"]
    for variant in ("ws", "wsd"):
        yield "3b", variant, rec["b3"][variant]
        yield "3c", variant, rec["c3"][variant]
        yield "3d", variant, rec["d3"][variant]


def main():
    stages = json.loads((R / "study3_stages.json").read_text(encoding="utf-8"))
    rows = []
    for key, rec in stages.items():
        if key.startswith("_"):
            continue
        model = rec["baseline"]["model"]
        grouping = rec["baseline"]["grouping"]
        wcase = rec["baseline"]["weight_case"]
        for stage, variant, v in stage_rows(rec):
            row = dict(model=model, grouping=grouping, three_b=variant,
                       weights=wcase, stage=stage, label="projected")
            for t in TERMS:
                row[t] = float(v[t])
            row["rf_count"] = v.get("rf_count", v.get("rf_count", ""))
            rows.append(row)

    fields = ["model", "grouping", "three_b", "weights", "stage"] + TERMS \
        + ["rf_count", "label"]
    with open(R / "study3_energy_terms.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=fields)
        w.writeheader()
        w.writerows(rows)

    # markdown: one section per (model, grouping, weights); 3b variant as rows
    lines = ["# Study 3 - energy term table (uJ per inference)", "",
             "All energy numbers in this table are **projected** (measured activity counts x "
             "simulated / characterized unit prices). Unit-price labels: SRAM and RF prices "
             "= simulated (CACTI, 360 K); E_AC / E_MAC / E_HOP = characterized. SOP, spike, "
             "event and hop counts = measured; t_inf = projected.", ""]
    groups = {}
    for row in rows:
        g = (row["model"], row["grouping"], row["weights"])
        groups.setdefault(g, []).append(row)
    for (model, grouping, wcase), rs in groups.items():
        lines.append(f"## {model} | {grouping} | weights {wcase}")
        lines.append("")
        header = "| stage | 3b | " + " | ".join(
            ["syn", "neuron", "state", "delay", "window", "wread", "leak",
             "comm", "**total**"]) + " |"
        lines.append(header)
        lines.append("|---|---|" + "---|" * len(TERMS))
        for r in rs:
            lines.append(f"| {r['stage']} | {r['three_b']} | " + " | ".join(
                f"{r[t]:.3f}" for t in TERMS[:-1]) + f" | **{r['total_uJ']:.3f}** |")
        lines.append("")
    (R / "study3_energy_terms.md").write_text("\n".join(lines), encoding="utf-8")

    print("wrote", R / "study3_energy_terms.csv")
    print("wrote", R / "study3_energy_terms.md")
    print("rows:", len(rows))


if __name__ == "__main__":
    main()
