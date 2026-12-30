"""Main-configuration per-stage tables (target-core grouping; wsd for 3b+).

Writes results/study3_main_tables.md.  Main configuration per advisor email 6:
target-core grouping, wsd, both weight cases; 3e method a.
"""
import json
import pathlib

HERE = pathlib.Path(__file__).resolve().parent
ROOT = HERE.parent
R = ROOT / "results"


def leak_other(c):
    return c.get("leak_sram_uJ", 0.0) + c.get("leak_rf_uJ", 0.0)


def row(model, wc, V):
    return ("| %s | %s | %.3f | %.3f | %.3f | %.3f | %.3f | %.3f | %.3f | "
            "%.6f | %.3f | **%.3f** |" % (
                model, wc, V["synaptic_uJ"], V["neuron_uJ"], V["state_uJ"],
                V["delay_read_uJ"], V["window_read_uJ"], V["weight_read_uJ"],
                leak_other(V), V["weight_leak_uJ"], V["comm_uJ"],
                V["total_uJ"]))


HEAD = ("| model | weights | syn | neuron | state | delay | window | wread "
        "| leak | weight leak | comm | **total** |\n"
        "|---|---|---|---|---|---|---|---|---|---|---|---|")


def main():
    d = json.loads((R / "study3_stages.json").read_text(encoding="utf-8"))
    out = []
    for st, key, var in (("baseline", "baseline", None), ("3a", "a3", None),
                         ("3b", "b3", "wsd"), ("3c", "c3", "wsd"),
                         ("3d", "d3", "wsd")):
        out += ["### " + st, "", HEAD]
        for model in ("delay_model_B2bit", "LIF", "MC"):
            for wc in ("resident", "sram_r4"):
                rec = d[f"{model}|target_group|{wc}"]
                V = rec[key] if var is None else rec[key][var]
                out.append(row(model, wc, V))
        out.append("")
    out += ["### 3e", "", HEAD]
    for model in ("delay_model_B2bit", "LIF", "MC"):
        for wc in ("resident", "sram_r4"):
            rec = d[f"{model}|target_group|{wc}"]
            out.append(row(model, wc, rec["e3"]["wsd"]))
    out += ["", "### 3e-b (delay, method b, wsd)", "", HEAD]
    for wc in ("resident", "sram_r4"):
        rec = d[f"delay_model_B2bit|target_group|{wc}"]
        out.append(row("delay_model_B2bit", wc, rec["e3"]["b_wsd"]))
    out.append("")
    out_dir = R / "main"
    out_dir.mkdir(parents=True, exist_ok=True)
    (out_dir / "study3_main_tables.md").write_text("\n".join(out), encoding="utf-8")
    print("\n".join(out))


if __name__ == "__main__":
    main()
