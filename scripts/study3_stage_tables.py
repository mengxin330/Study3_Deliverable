"""Generate the full-coverage per-stage tables (3a-3e) as markdown.

Rows: every configuration (model x grouping x weight case x 3b scope) for the
stage; columns: every energy term + total.  weight leak is its own column.
Written to results/study3_stage_tables.md (and printed).
"""
import json
import pathlib

HERE = pathlib.Path(__file__).resolve().parent
ROOT = HERE.parent
R = ROOT / "results"

TERMS = ["synaptic_uJ", "neuron_uJ", "state_uJ", "delay_read_uJ",
         "window_read_uJ", "weight_read_uJ", "leak_other_uJ",
         "weight_leak_uJ", "comm_uJ", "total_uJ"]
HEAD = ["model", "grouping", "weights", "3b", "syn", "neuron", "state",
        "delay", "window", "wread", "leak", "weight leak", "comm", "**total**"]


def leak_other(v):
    return float(v.get("leak_sram_uJ", 0.0) + v.get("leak_rf_uJ", 0.0))


def row_suffix(rec, stage, variant="ws"):
    if stage == "3a":
        return rec["a3"]
    if stage == "3e":
        return rec["e3"][variant]
    if stage == "3e-b":
        return rec["e3"]["b_" + variant]
    return rec["b3" if stage == "3b" else
                ("c3" if stage == "3c" else "d3")][variant]


def fmt(c):
    vals = []
    for t in TERMS[:-1]:
        if t == "leak_other_uJ":
            vals.append(f"{leak_other(c):.3f}")
        elif t == "weight_leak_uJ":
            vals.append(f"{c[t]:.6f}")
        else:
            vals.append(f"{c[t]:.3f}")
    return " | ".join(vals) + f" | **{c['total_uJ']:.3f}**"


def main():
    d = json.loads((R / "study3_stages.json").read_text(encoding="utf-8"))
    recs = {k: v for k, v in d.items() if not k.startswith("_")}
    out = []
    for stage in ("3a", "3b", "3c", "3d", "3e", "3e-b"):
        out.append(f"## {stage}")
        out.append("")
        out.append("| " + " | ".join(HEAD) + " |")
        out.append("|" + "---|" * len(HEAD))
        for key, rec in recs.items():
            model = rec["baseline"]["model"]
            grouping = rec["baseline"]["grouping"]
            wcase = rec["baseline"]["weight_case"]
            if stage == "3e-b":
                if model != "delay_model_B2bit":
                    continue
                variants = ["wsd"]
            elif model == "delay_model_B2bit":
                variants = ["ws", "wsd"] if stage != "3a" else ["-"]
            else:
                if grouping != "target_group":
                    continue
                variants = ["ws"] if stage != "3a" else ["-"]
            for variant in variants:
                r = row_suffix(rec, stage, variant if variant != "-" else "ws")
                label = variant if variant != "-" else "-"
                if model != "delay_model_B2bit" and stage not in ("3a", "3e-b"):
                    label = "ws (=wsd)"
                line = f"| {model} | {grouping} | {wcase} | {label} | {fmt(r)} |"
                out.append(line)
        out.append("")
    out_dir = R / "appendix"
    out_dir.mkdir(parents=True, exist_ok=True)
    (out_dir / "study3_stage_tables.md").write_text("\n".join(out), encoding="utf-8")
    print("\n".join(out))


if __name__ == "__main__":
    main()
