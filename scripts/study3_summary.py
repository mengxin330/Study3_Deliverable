"""Study 3 Step 4: summary tables — every stage 3a–3e (main 300 K LSTP + 360 K lstp sensitivity).

Writes results/main/study3_summary.md and results/main/study3_sensitivity_360K.json.

Main configuration: target-core grouping, wsd, both weight cases; final includes
3e (method a).  The 360 K sensitivity uses the same itrs-lstp cells at 360 K
(only the leakage changes; read/write/access stay the same).
"""
import json
import pathlib

import numpy as np

HERE = pathlib.Path(__file__).resolve().parent
ROOT = HERE.parent
R = ROOT / "results"
MAIN = R / "main"

# main: 300 K, itrs-lstp
M = dict(E_READ=8.40586, E_WRITE=9.00727, RF_READ=1.65919, RF_WRITE=1.82097,
         P_LEAK=2.931e-12, RF_LEAK=6.58888e-9)
# sensitivity: 360 K, itrs-lstp (same read/write/access, leakage x12.87)
S = dict(E_READ=8.40586, E_WRITE=9.00727, RF_READ=1.65919, RF_WRITE=1.82097,
         P_LEAK=3.773e-11, RF_LEAK=8.48073e-8)

WEIGHTS = {"delay_model_B2bit": 5554816, "LIF": 6015616, "MC": 6421120}
NS = 2264


def scale(rec, stage, variant, p, model, t_inf):
    """Return a copy of a stage record with the unit prices in p."""
    c = json.loads(json.dumps(rec))
    rf = stage not in ("baseline", "3a")
    delay_rf = rf and variant == "wsd"
    r_sram = p["E_READ"] / M["E_READ"]
    w_sram = p["E_WRITE"] / M["E_WRITE"]
    r_rf = p["RF_READ"] / M["RF_READ"]
    w_rf = p["RF_WRITE"] / M["RF_WRITE"]
    state_sram = (p["E_READ"] + p["E_WRITE"]) / (M["E_READ"] + M["E_WRITE"])
    state_rf = (p["RF_READ"] + p["RF_WRITE"]) / (M["RF_READ"] + M["RF_WRITE"])
    c["state_uJ"] = c["state_uJ"] * (state_rf if rf else state_sram)
    c["delay_read_uJ"] = c["delay_read_uJ"] * (r_rf if delay_rf else r_sram)
    c["window_read_uJ"] = c["window_read_uJ"] * (r_rf if rf else r_sram)
    c["weight_read_uJ"] = c["weight_read_uJ"] * r_sram
    if "queue_uJ" in c:
        c["queue_uJ"] = c["queue_uJ"] * r_rf
    wb = WEIGHTS[model]
    if stage in ("baseline", "3a"):
        sram_bits = c["bits"] if stage == "baseline" else c["bits_sram"]
        rf_count = 0
    else:
        sram_bits = c["sram_bits"]
        rf_count = c["rf_count"]
    c["leak_sram_uJ"] = (sram_bits - wb) * p["P_LEAK"] * t_inf
    c["weight_leak_uJ"] = wb * p["P_LEAK"] * t_inf
    c["leak_rf_uJ"] = rf_count * p["RF_LEAK"] * t_inf
    c["leak_uJ"] = c["leak_sram_uJ"] + c["weight_leak_uJ"] + c["leak_rf_uJ"]
    c["total_uJ"] = (c["synaptic_uJ"] + c["neuron_uJ"] + c["state_uJ"]
                     + c["delay_read_uJ"] + c["window_read_uJ"]
                     + c["weight_read_uJ"] + c["leak_uJ"] + c["comm_uJ"]
                     + c.get("queue_uJ", 0.0))
    return c


def stage_totals(rec, model, p):
    t_inf = rec["baseline"]["t_inf_us"]
    e3b = rec["e3"].get("b_wsd", rec["e3"]["wsd"])
    return dict(
        baseline=scale(rec["baseline"], "baseline", "-", p, model, t_inf)["total_uJ"],
        a3=scale(rec["a3"], "3a", "-", p, model, t_inf)["total_uJ"],
        b3=scale(rec["b3"]["wsd"], "3b", "wsd", p, model, t_inf)["total_uJ"],
        c3=scale(rec["c3"]["wsd"], "3c", "wsd", p, model, t_inf)["total_uJ"],
        d3=scale(rec["d3"]["wsd"], "3d", "wsd", p, model, t_inf)["total_uJ"],
        e3a=scale(rec["e3"]["wsd"], "3e", "wsd", p, model, t_inf)["total_uJ"],
        e3b=scale(e3b, "3e", "wsd", p, model, t_inf)["total_uJ"],
    )


def main():
    stages = json.loads((R / "study3_stages.json").read_text(encoding="utf-8"))
    rows = []
    for model in ("delay_model_B2bit", "LIF", "MC"):
        for wcase in ("resident", "sram_r4"):
            rec = stages[f"{model}|target_group|{wcase}"]
            cur = stage_totals(rec, model, M)
            sens = stage_totals(rec, model, S)
            f360 = scale(rec["e3"]["wsd"], "3e", "wsd", S, model,
                         rec["baseline"]["t_inf_us"])
            rows.append(dict(model=model, weights=wcase,
                             stages={k: cur[k] for k in cur},
                             stages_360K={k: sens[k] for k in sens},
                             leak_360K=f360["leak_uJ"],
                             total_360K=f360["total_uJ"],
                             reduction_pct=(cur["baseline"] - cur["e3a"])
                             / cur["baseline"] * 100.0,
                             reduction_x=cur["baseline"] / cur["e3a"],
                             reduction_360K_pct=(sens["baseline"] - sens["e3a"])
                             / sens["baseline"] * 100.0,
                             reduction_360K_x=sens["baseline"] / sens["e3a"]))
    names = {"delay_model_B2bit": "delay (B 2-bit)", "LIF": "LIF", "MC": "MC"}
    hdr = ("| model | weights | baseline | 3a | 3b | 3c | 3d | 3e-a | 3e-b | "
           "reduction % | reduction × |")
    sep = "|---|---|---|---|---|---|---|---|---|---|---|"

    def tbl(key, extra=False):
        out = [hdr + (" leak 360K | total 360K |" if extra else ""),
               sep + ("---|---|" if extra else "")]
        for r in rows:
            st = r[key]
            line = (f"| {names[r['model']]} | {r['weights']} | "
                    + " | ".join(f"{st[k]:.3f}" for k in
                                 ("baseline", "a3", "b3", "c3", "d3",
                                  "e3a", "e3b"))
                    + f" | {r['reduction_pct' if key == 'stages' else 'reduction_360K_pct']:.2f} %"
                    + f" | {r['reduction_x' if key == 'stages' else 'reduction_360K_x']:.2f} |")
            if extra:
                line += f" {r['leak_360K']:.6f} | {r['total_360K']:.3f} |"
            out.append(line)
        return out

    def red_tbl(key):
        out = ["| model | weights | 3a | 3b | 3c | 3d | 3e-a | 3e-b |",
               "|---|---|---|---|---|---|---|---|"]
        for r in rows:
            st = r[key]
            base = st["baseline"]
            cells = [f"{100 * (base - st[k]) / base:.2f} % / {base / st[k]:.2f}×"
                     for k in ("a3", "b3", "c3", "d3", "e3a", "e3b")]
            out.append(f"| {names[r['model']]} | {r['weights']} | "
                       + " | ".join(cells) + " |")
        return out

    lines = [
        "# Study 3 - summary (target-core grouping, wsd)", "",
        "Final = baseline -> 3a -> 3b (wsd) -> 3c -> 3d -> 3e (method a). 300 K and "
        "360 K both use the itrs-lstp cells (CACTI, simulated); at 360 K only the "
        "leakage changes (read/write/access stay the same).",
        "Weight leakage is included in both weight cases (separate column in the term table).",
        "LIF and MC have no delay mechanism: their 3e-a = 3e-b = 3d.",
        "Limitation (clock frequency): LSTP SRAM access time 1.08366 ns > 0.5 ns at "
        "2 GHz (single-cycle max clock ~0.92 GHz, RF ~1.56 GHz); t_inf keeps F = 2 GHz.",
        "",
        "## 300 K, itrs-lstp", "",
    ] + tbl("stages") + ["", "**Reduction vs baseline (%) / ×**", ""] \
      + red_tbl("stages") + [
        "", "## 360 K, itrs-lstp", "",
    ] + tbl("stages_360K") + ["", "**Reduction vs baseline (%) / ×**", ""] \
      + red_tbl("stages_360K") + [""]

    q = json.loads((MAIN / "study3_3e_queue.json").read_text(encoding="utf-8"))
    peak = np.load(MAIN / "study3_3e_queue_peak.npy")
    qsum = float(peak.sum())
    qwords = int(np.ceil(peak * 14 / 64).sum())
    cj = json.loads((R / "study3_comm_all_layers.json").read_text(
        encoding="utf-8"))["delay_model_B2bit"]
    unmerged = cj["unmerged"]["spikes_h2"] / NS * 53
    merged = cj["merged"]["groups_h2"] / NS * 53
    lines += ["## Queue size (3e, method b; queue in RF)", "",
              "| item | value |", "|---|---|",
              "| entry | 14 bit (source neuron 8 + target core 6), 4 entries per 64-bit word |",
              f"| peak pending entries per core (max over samples) | {int(peak.max())} entries, {int(np.ceil(peak.max() / 4))} words |",
              f"| peak pending entries, all cores | {int(qsum)} entries |",
              f"| queue storage | {qwords * 64} bit ({qwords} words), part of the 3e-b RF total (1,426 banks) |",
              f"| queue writes / reads | {q['words_written_per_inference']:,.2f} / {q['words_read_per_inference']:,.2f} words per inference (total {q['words_write_plus_read_per_inference']:,.2f}) |",
              "", "## Packet count (hidden2 layer, per inference)", "",
              "| stage | 3a | 3b | 3c | 3d | 3e |",
              "|---|---|---|---|---|---|",
              f"| packets | {unmerged:,.1f} | {unmerged:,.1f} | {unmerged:,.1f} | {merged:,.1f} | {merged:,.1f} |",
              ""]
    MAIN.mkdir(parents=True, exist_ok=True)
    (MAIN / "study3_summary.md").write_text("\n".join(lines), encoding="utf-8")
    (MAIN / "study3_sensitivity_360K.json").write_text(
        json.dumps(rows, indent=2), encoding="utf-8")
    print("\n".join(lines))


if __name__ == "__main__":
    main()
