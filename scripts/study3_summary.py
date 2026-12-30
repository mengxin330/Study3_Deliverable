"""Study 3 Step 4 Item 4: summary tables (main 300 K LSTP + 360 K hp sensitivity).

Writes results/study3_summary.md and results/study3_sensitivity_360K.json.

Main configuration: target-core grouping, wsd, both weight cases; the final
total includes 3e (method a).  The 360 K hp values are derived exactly from
the 300 K LSTP records by re-applying the 360 K unit prices (SRAM/RF read,
write, leakage).
"""
import json
import pathlib

import numpy as np

HERE = pathlib.Path(__file__).resolve().parent
ROOT = HERE.parent
R = ROOT / "results"

# main: 300 K, itrs-lstp
M = dict(E_READ=8.40586, E_WRITE=9.00727, RF_READ=1.65919, RF_WRITE=1.82097,
         P_LEAK=2.931e-12, RF_LEAK=6.58888e-9)
# sensitivity: 360 K, itrs-hp
S = dict(E_READ=7.19637, E_WRITE=7.39339, RF_READ=1.39656, RF_WRITE=1.50818,
         P_LEAK=1.688e-7, RF_LEAK=3.83067e-4)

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
    t_inf = t_inf
    c["leak_sram_uJ"] = (sram_bits - wb) * p["P_LEAK"] * t_inf
    c["weight_leak_uJ"] = wb * p["P_LEAK"] * t_inf
    c["leak_rf_uJ"] = rf_count * p["RF_LEAK"] * t_inf
    c["leak_uJ"] = c["leak_sram_uJ"] + c["weight_leak_uJ"] + c["leak_rf_uJ"]
    c["total_uJ"] = (c["synaptic_uJ"] + c["neuron_uJ"] + c["state_uJ"]
                     + c["delay_read_uJ"] + c["window_read_uJ"]
                     + c["weight_read_uJ"] + c["leak_uJ"] + c["comm_uJ"]
                     + c.get("queue_uJ", 0.0))
    return c


def main():
    stages = json.loads((R / "study3_stages.json").read_text(encoding="utf-8"))
    rows = []
    for model in ("delay_model_B2bit", "LIF", "MC"):
        for wcase in ("resident", "sram_r4"):
            key = f"{model}|target_group|{wcase}"
            rec = stages[key]
            base = rec["baseline"]
            fin = rec["e3"]["wsd"]
            b360 = scale(base, "baseline", "-", S, model, base["t_inf_us"])
            f360 = scale(fin, "3e", "wsd", S, model, base["t_inf_us"])
            rows.append(dict(
                model=model, weights=wcase,
                baseline_uJ=base["total_uJ"],
                final_uJ=fin["total_uJ"],
                reduction_pct=(base["total_uJ"] - fin["total_uJ"])
                / base["total_uJ"] * 100.0,
                reduction_x=base["total_uJ"] / fin["total_uJ"],
                baseline_360K_uJ=b360["total_uJ"],
                final_360K_uJ=f360["total_uJ"],
                reduction_360K_pct=(b360["total_uJ"] - f360["total_uJ"])
                / b360["total_uJ"] * 100.0,
                reduction_360K_x=b360["total_uJ"] / f360["total_uJ"],
            ))
    names = {"delay_model_B2bit": "delay (B 2-bit)", "LIF": "LIF",
             "MC": "MC"}
    lines = ["# Study 3 - summary (main configuration: target-core grouping, wsd)", "",
             "Final = baseline -> 3a -> 3b (wsd) -> 3c -> 3d -> 3e (method a).",
             "Baseline uses the Step 1 accounting (per-synapse delay table, full window copies, unmerged packets).",
             "Weight leakage is included in both weight cases (it is a separate column in the term table).",
             "Limitation (clock frequency): LSTP SRAM access time 1.08366 ns > 0.5 ns at 2 GHz (single-cycle max clock ~0.92 GHz, RF ~1.56 GHz); t_inf keeps F = 2 GHz.",
             "",
             "## Main: 300 K, itrs-lstp (CACTI, simulated)", "",
             "| model | weights | baseline uJ | final uJ | reduction % | reduction x |",
             "|---|---|---|---|---|---|"]
    for r in rows:
        lines.append(f"| {names[r['model']]} | {r['weights']} | "
                     f"{r['baseline_uJ']:.3f} | {r['final_uJ']:.3f} | "
                     f"{r['reduction_pct']:.2f} % | {r['reduction_x']:.2f} |")
    lines += ["", "## Sensitivity: 360 K, itrs-hp (CACTI, simulated)", "",
              "| model | weights | baseline uJ | final uJ | reduction % | reduction x |",
              "|---|---|---|---|---|---|"]
    for r in rows:
        lines.append(f"| {names[r['model']]} | {r['weights']} | "
                     f"{r['baseline_360K_uJ']:.3f} | {r['final_360K_uJ']:.3f} | "
                     f"{r['reduction_360K_pct']:.2f} % | {r['reduction_360K_x']:.2f} |")
    q = json.loads((R / "main" / "study3_3e_queue.json").read_text(encoding="utf-8"))
    peak = np.load(R / "main" / "study3_3e_queue_peak.npy")
    qsum = float(peak.sum())
    qwords = int(np.ceil(peak * 14 / 64).sum())
    cj = json.loads((R / "study3_comm_all_layers.json").read_text(
        encoding="utf-8"))["delay_model_B2bit"]
    unmerged = cj["unmerged"]["spikes_h2"] / NS * 53
    merged = cj["merged"]["groups_h2"] / NS * 53
    lines += ["", "## Queue size (3e, method b; queue in RF)", "",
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
    out_dir = R / "main"
    out_dir.mkdir(parents=True, exist_ok=True)
    (out_dir / "study3_summary.md").write_text("\n".join(lines), encoding="utf-8")
    (out_dir / "study3_sensitivity_360K.json").write_text(
        json.dumps(rows, indent=2), encoding="utf-8")
    print("\n".join(lines))


if __name__ == "__main__":
    main()
