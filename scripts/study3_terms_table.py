"""Study 3 Step 4: the table with each energy term (all configurations, flat).

Reads results/study3_stages.json and writes
  results/study3_energy_terms.csv        (one row per model/config/stage)
  results/study3_energy_terms.md         (same, markdown)

Columns: main 300 K LSTP prices. weight leakage is a separate column
(weight_leak_uJ) in both weight cases; the two cases differ only in
weight_read_uJ.  Stages: baseline, 3a, 3b/3c/3d (ws / wsd), 3e (method a) and
3e-b (delay model, method b comparison).
"""
import csv
import json
import pathlib

HERE = pathlib.Path(__file__).resolve().parent
ROOT = HERE.parent
R = ROOT / "results"

TERMS = ["synaptic_uJ", "neuron_uJ", "state_uJ", "delay_read_uJ",
         "window_read_uJ", "weight_read_uJ", "leak_other_uJ",
         "weight_leak_uJ", "comm_uJ", "total_uJ"]
STAGES = ["baseline", "3a", "3b", "3c", "3d", "3e", "3e-b"]


def leak_other(v):
    return float(v.get("leak_sram_uJ", 0.0) + v.get("leak_rf_uJ", 0.0))


def stage_rows(rec):
    """Yield (stage, variant, record)."""
    yield "baseline", "-", rec["baseline"]
    yield "3a", "-", rec["a3"]
    for variant in ("ws", "wsd"):
        yield "3b", variant, rec["b3"][variant]
        yield "3c", variant, rec["c3"][variant]
        yield "3d", variant, rec["d3"][variant]
        yield "3e", variant, rec["e3"][variant]
    for variant in ("ws", "wsd"):
        k = "b_" + variant
        if k in rec["e3"]:
            yield "3e-b", variant, rec["e3"][k]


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
            for t in ("synaptic_uJ", "neuron_uJ", "state_uJ",
                      "delay_read_uJ", "window_read_uJ", "weight_read_uJ",
                      "comm_uJ", "total_uJ"):
                row[t] = float(v[t])
            row["leak_other_uJ"] = leak_other(v)
            row["weight_leak_uJ"] = float(v["weight_leak_uJ"])
            row["rf_count"] = v.get("rf_count", "")
            rows.append(row)

    fields = ["model", "grouping", "three_b", "weights", "stage"] + TERMS \
        + ["rf_count", "label"]
    out_dir = R / "appendix"
    out_dir.mkdir(parents=True, exist_ok=True)
    with open(out_dir / "study3_energy_terms.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=fields)
        w.writeheader()
        w.writerows(rows)

    lines = ["# Study 3 - energy term table (uJ per inference)", "",
             "All energy numbers in this table are **projected** (measured activity counts x "
             "simulated / characterized unit prices). Unit-price labels: SRAM and RF prices "
             "= simulated (CACTI, 45 nm, 300 K, itrs-lstp, main); E_AC / E_MAC / E_HOP = "
             "characterized. SOP, spike, event and hop counts = measured; t_inf = projected.",
             "",
             "The weight leakage is reported separately (`weight_leak_uJ`): the weights are "
             "stored in BOTH weight cases; the two cases differ only in `weight_read_uJ`.",
             ""]
    groups = {}
    for row in rows:
        g = (row["model"], row["grouping"], row["weights"])
        groups.setdefault(g, []).append(row)
    for (model, grouping, wcase), rs in groups.items():
        lines.append(f"## {model} | {grouping} | weights {wcase}")
        lines.append("")
        header = "| stage | 3b | " + " | ".join(
            ["syn", "neuron", "state", "delay", "window", "wread", "leak",
             "weight leak", "comm", "**total**"]) + " |"
        lines.append(header)
        lines.append("|---|---|" + "---|" * len(TERMS))
        for r in rs:
            lines.append(f"| {r['stage']} | {r['three_b']} | " + " | ".join(
                f"{r[t]:.3f}" if t != "weight_leak_uJ" else f"{r[t]:.6f}"
                for t in TERMS[:-1]) + f" | **{r['total_uJ']:.3f}** |")
        lines.append("")
    (out_dir / "study3_energy_terms.md").write_text("\n".join(lines), encoding="utf-8")

    print("wrote", out_dir / "study3_energy_terms.csv")
    print("wrote", out_dir / "study3_energy_terms.md")
    print("rows:", len(rows))


if __name__ == "__main__":
    main()
