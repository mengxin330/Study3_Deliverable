"""Main-configuration per-stage tables (target-core grouping; wsd for 3b+).

Writes results/main/study3_main_tables.md.  Main configuration: target-core
grouping, wsd, both weight cases; 3e method a.  Each table also shows the
360 K itrs-lstp leakage term and the 360 K total for that stage.
"""
import json
import pathlib
import sys

HERE = pathlib.Path(__file__).resolve().parent
ROOT = HERE.parent
R = ROOT / "results"
sys.path.insert(0, str(HERE))

from study3_summary import M, S, scale  # noqa: E402


def leak_other(c):
    return c.get("leak_sram_uJ", 0.0) + c.get("leak_rf_uJ", 0.0)


def row(model, wc, V, V360):
    return ("| %s | %s | %.3f | %.3f | %.3f | %.3f | %.3f | %.3f | %.3e | "
            "%.3e | %.6f | %.6f | %.3f | **%.3f** | %.3f |" % (
                model, wc, V["synaptic_uJ"], V["neuron_uJ"], V["state_uJ"],
                V["delay_read_uJ"], V["window_read_uJ"], V["weight_read_uJ"],
                leak_other(V), leak_other(V360), V["weight_leak_uJ"],
                V360["weight_leak_uJ"], V["comm_uJ"], V["total_uJ"],
                V360["total_uJ"]))


HEAD = ("| model | weights | syn | neuron | state | delay | window | wread "
        "| leak | leak 360K | weight leak | weight leak 360K | comm | **total** | "
        "total 360K |\n"
        "|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|")


def stage_rows(d, stage, key, var):
    out = []
    for model in ("delay_model_B2bit", "LIF", "MC"):
        for wc in ("resident", "sram_r4"):
            rec = d[f"{model}|target_group|{wc}"]
            V = rec[key] if var is None else rec[key][var]
            t_inf = rec["baseline"]["t_inf_us"]
            V360 = scale(V, stage, var if var else "wsd", S, model, t_inf)
            out.append(row(model, wc, V, V360))
    return out


def main():
    d = json.loads((R / "study3_stages.json").read_text(encoding="utf-8"))
    out = []
    for st, key, var in (("baseline", "baseline", None), ("3a", "a3", None),
                         ("3b", "b3", "wsd"), ("3c", "c3", "wsd"),
                         ("3d", "d3", "wsd")):
        out += ["### " + st, "", HEAD] + stage_rows(d, st, key, var) + [""]
    out += ["### 3e", "", HEAD]
    for model in ("delay_model_B2bit", "LIF", "MC"):
        for wc in ("resident", "sram_r4"):
            rec = d[f"{model}|target_group|{wc}"]
            V = rec["e3"]["wsd"]
            V360 = scale(V, "3e", "wsd", S, model,
                         rec["baseline"]["t_inf_us"])
            out.append(row(model, wc, V, V360))
    out += ["", "### 3e-b (delay, method b, wsd)", "", HEAD]
    for wc in ("resident", "sram_r4"):
        rec = d[f"delay_model_B2bit|target_group|{wc}"]
        V = rec["e3"]["b_wsd"]
        V360 = scale(V, "3e", "wsd", S, "delay_model_B2bit",
                     rec["baseline"]["t_inf_us"])
        out.append(row("delay_model_B2bit", wc, V, V360))
    out.append("")
    out_dir = R / "main"
    out_dir.mkdir(parents=True, exist_ok=True)
    (out_dir / "study3_main_tables.md").write_text("\n".join(out), encoding="utf-8")
    print("\n".join(out))


if __name__ == "__main__":
    main()
