"""Study 3: cumulative stages 3a -> 3b -> 3c -> 3d.

Baseline (Step 1) -> 3a core-pair delays (B 2-bit) -> 3b fast tier (two
variants: window+state; window+state+B2 delay table) -> 3c event-triggered
updates -> 3d merged packets.

Prices: SRAM 7.19637 / 7.39339 pJ, RF 1.39656 / 1.50818 pJ per 64-bit word;
SRAM leak 1.688e-7 W/bit, RF leak 0.383067 mW per 256 B RF (360 K, CACTI).
"""
import json
import math
import pathlib

import numpy as np

HERE = pathlib.Path(__file__).resolve().parent
ROOT = HERE.parent
S1 = ROOT.parent / "Study1_Deliverable_v2"
V2 = ROOT.parent / "Study2_Deliverable_V2"
R = ROOT / "results"

T = 100
NCORES = 54
NS = 2264

E_READ = 7.19637
E_WRITE = 7.39339
RF_READ = 1.39656
RF_WRITE = 1.50818
P_LEAK = 11.0621e-3 / 65536        # W/bit, SRAM 360 K
RF_LEAK = 0.383067e-3              # W per 256 B RF, 360 K
RF_BITS = 2048

E_AC = 0.9
E_MAC = 4.6
E_HOP = 3.5

# per-model bit inventory (delay model baseline = per-synapse 393,216 bit)
BITS = {
    "delay_model_B2bit": dict(state=16384, delay_base=393216, delay_b2=155648,
                              window_copy=256 * 59, n_copies=54,
                              weights=5554816, N=512, d=1),
    "LIF": dict(state=22528, delay_base=0, delay_b2=0, window_copy=0,
                n_copies=0, weights=6015616, N=704, d=1),
    "MC": dict(state=180224, delay_base=0, delay_b2=0, window_copy=0,
               n_copies=0, weights=6421120, N=704, d=8),
}

# delay reads after 3a: B 2-bit dense words per inference (target / source)
B2_DELAY_WORDS = {"target_group": 237200, "source_group": 1674000}
WINDOW_WORDS = {"target_group": 102400, "source_group": 1382400}


def seq_assign(n, ncores=NCORES):
    return np.minimum((np.arange(n) * ncores) // n, ncores - 1)


def rf_counts(mix_assign):
    """RF count per model: (window+state), (window+state+delay) -- per core ceil.

    delay: hidden1 = 64 cores x 4, hidden2 = mix90 (54 cores); window copy only
    on the hidden2 target cores; delay (D+residual) only on the hidden2 cores.
    LIF/MC: Study 1 placement (724 neurons over 64 cores), state only.
    """
    kh2 = np.bincount(mix_assign, minlength=64)[:64]
    kh1 = np.bincount(np.arange(256) // 4, minlength=64)[:64]
    ws = wsd = 0
    for c in range(64):
        st = 32 * (kh1[c] + kh2[c])
        w = 15104 if kh2[c] > 0 else 0
        ws += int(np.ceil((w + st) / RF_BITS))
        db = (512 * kh2[c] + 54 * 6) if kh2[c] > 0 else 0
        wsd += int(np.ceil((w + st + db) / RF_BITS))

    h1c = (np.arange(352) * 64) // 724
    h2c = (np.arange(352, 704) * 64) // 724
    kst = np.bincount(np.concatenate([h1c, h2c]), minlength=64)[:64]
    lif = int(np.ceil((32 * 1 * kst) / RF_BITS).sum())
    mc = int(np.ceil((32 * 8 * kst) / RF_BITS).sum())
    return {
        "delay_model_B2bit": dict(ws=int(ws), wsd=int(wsd)),
        "LIF": dict(ws=int(lif), wsd=int(lif)),
        "MC": dict(ws=int(mc), wsd=int(mc)),
    }


def main():
    base = json.loads((R / "study3_baseline.json").read_text(encoding="utf-8"))
    ev = json.loads((R / "study3_events.json").read_text(encoding="utf-8"))
    perstep = np.load(R / "study3_events_perstep.npz")
    swp = np.load(R / "study3_state_words_perstep.npz")
    cj_all = json.loads((R / "study3_comm_all_layers.json").read_text(
        encoding="utf-8"))

    mix_assign = np.load(
        V2 / "placements" / "placement_k3_mix90pct_cap16_retrained.npz")["assign"]
    rfc = rf_counts(mix_assign)

    stages_out = {}
    for model in ("delay_model_B2bit", "LIF", "MC"):
        b = BITS[model]
        t_inf = None
        for key, v in base.items():
            if key == "_notes" or not key.startswith(model + "|"):
                continue
            t_inf = v["t_inf_us"]
            break
        assert t_inf is not None

        # event-triggered per-step updated-neuron counts
        upd = perstep[model].astype(np.int64)              # (NS, T)
        d = b["d"]
        ev_state_words = float(swp[model].astype(np.int64).sum(axis=1).mean())
        ev_updates = float(upd.sum(axis=1).mean())

        for key, v in base.items():
            if key == "_notes":
                continue
            parts = key.split("|")
            if parts[0] != model:
                continue
            grouping, wcase = parts[1], parts[2]
            weight_bits = v["bits"] - (b["state"] + b["delay_base"]
                                       + b["window_copy"] * b["n_copies"])
            # for resident weight_bits in base bits is 0 already
            if wcase == "resident":
                weight_bits = 0

            syn = v["synaptic_uJ"]
            neu = v["neuron_uJ"]
            state = v["state_uJ"]
            dly = v["delay_read_uJ"]
            win = v["window_read_uJ"]
            wread = v["weight_read_uJ"]
            comm = v["comm_uJ"]
            windows_all = b["window_copy"] * b["n_copies"]

            a3 = dict(synaptic_uJ=syn, neuron_uJ=neu, state_uJ=state,
                      delay_read_uJ=dly, window_read_uJ=win,
                      weight_read_uJ=wread,
                      leak_uJ=v["leak_uJ"], comm_uJ=comm)

            # --- 3a: core-pair delays (B 2-bit) -----------------------------
            if model == "delay_model_B2bit":
                a3["delay_read_uJ"] = B2_DELAY_WORDS[grouping] * E_READ / 1e6
                db = b["delay_b2"]
            else:
                db = 0
            bits_sram = b["state"] + db + windows_all + weight_bits
            a3["leak_uJ"] = (bits_sram * P_LEAK * t_inf
                             + 0.0)  # no RF yet
            a3["total_uJ"] = sum(a3[k] for k in (
                "synaptic_uJ", "neuron_uJ", "state_uJ", "delay_read_uJ",
                "window_read_uJ", "weight_read_uJ", "leak_uJ", "comm_uJ"))
            a3.update(dict(delay_bits=db, bits_sram=bits_sram,
                           window_copy_bits=windows_all))

            # --- 3b: fast tier (two variants) -------------------------------
            b3 = {}
            for variant in ("ws", "wsd"):
                c = dict(a3)
                delay_in_rf = (variant == "wsd" and model == "delay_model_B2bit")
                state_words = int(v["state_words_per_step"] * T)
                c["state_uJ"] = state_words * (RF_READ + RF_WRITE) / 1e6
                if model == "delay_model_B2bit":
                    c["window_read_uJ"] = WINDOW_WORDS[grouping] * RF_READ / 1e6
                if delay_in_rf:
                    c["delay_read_uJ"] = B2_DELAY_WORDS[grouping] * RF_READ / 1e6
                sram_bits = (0 if delay_in_rf else db) + weight_bits
                # state + window moved out of SRAM
                rf_n = rfc[model][variant]
                c["leak_uJ"] = (sram_bits * P_LEAK * t_inf
                                + rf_n * RF_LEAK * t_inf)
                c["total_uJ"] = sum(c[k] for k in (
                    "synaptic_uJ", "neuron_uJ", "state_uJ", "delay_read_uJ",
                    "window_read_uJ", "weight_read_uJ", "leak_uJ", "comm_uJ"))
                c.update(dict(rf_count=rf_n, sram_bits=sram_bits,
                              rf_bits=rf_n * RF_BITS))
                b3[variant] = c

            # --- 3c: event-triggered updates --------------------------------
            c3 = {}
            for variant in ("ws", "wsd"):
                c = dict(b3[variant])
                c["neuron_uJ"] = ev_updates * d * E_MAC / 1e6
                c["state_uJ"] = ev_state_words * (RF_READ + RF_WRITE) / 1e6
                c["total_uJ"] = sum(c[k] for k in (
                    "synaptic_uJ", "neuron_uJ", "state_uJ", "delay_read_uJ",
                    "window_read_uJ", "weight_read_uJ", "leak_uJ", "comm_uJ"))
                c.update(dict(events=ev_updates, state_words=ev_state_words))
                c3[variant] = c

            # --- 3d: merged packets -----------------------------------------
            d3 = {}
            cm = cj_all[model]["merged"]["comm_uJ"]
            for variant in ("ws", "wsd"):
                c = dict(c3[variant])
                c["comm_uJ"] = cm
                c["total_uJ"] = sum(c[k] for k in (
                    "synaptic_uJ", "neuron_uJ", "state_uJ", "delay_read_uJ",
                    "window_read_uJ", "weight_read_uJ", "leak_uJ", "comm_uJ"))
                d3[variant] = c

            rec = dict(baseline=v, a3=a3, b3=b3, c3=c3, d3=d3)
            stages_out[f"{model}|{grouping}|{wcase}"] = rec

    stages_out["_notes"] = {
        "step": "Study 3 cumulative stages: baseline -> 3a -> 3b (ws/wsd) -> 3c -> 3d",
        "placement": "delay: hidden1 64 cores x 4, hidden2 mix90 (54), out 61-63; LIF/MC: Study 1 sequential (724 neurons, 64 cores)",
        "unit_prices": "SRAM 7.19637/7.39339 pJ, RF 1.39656/1.50818 pJ per 64-bit word; SRAM leak 1.688e-7 W/bit, RF leak 0.383067 mW per 256 B RF (360 K, CACTI, simulated)",
        "3a": "delay table -> B 2-bit D (64x64x6) + 2-bit residual (65,536 values) = 155,648 bit; reads 237,200 (target) / 1,674,000 (source) words per inference",
        "3b": "ws = window + state in RF; wsd = + B 2-bit delay table in RF. RF counts per core: delay 442 / 512, LIF 63, MC 125; state/window/delay reads at RF price, RF leak added",
        "3c": "event = neuron receives >=1 arriving spike (all connection weights are non-zero); delay arrival t0+1+d_ij; closed-form decay cost not counted; state words per core ceil(u_c*d/2)",
        "3d": "merged packets, all layers: one packet per (sample, step, layer, source core) to each target core of that layer; same layer coverage as baseline (unmerged)",
        "labels": "energy numbers = projected; unit prices simulated (CACTI) or characterized (E_AC/E_MAC/E_HOP); spike/event/hop counts measured",
    }
    (R / "study3_stages.json").write_text(
        json.dumps(stages_out, indent=2), encoding="utf-8")
    print("wrote", R / "study3_stages.json")
    for model in ("delay_model_B2bit", "LIF", "MC"):
        for wcase in ("resident", "sram_r4"):
            keys = [k for k in stages_out if k.startswith(model + "|")]
            key = None
            for k in keys:
                if k.endswith("|" + wcase) and ("target_group" in k or model != "delay_model_B2bit"):
                    key = k
                    break
            if key is None:
                continue
            rec = stages_out[key]
            print(f"== {model} | {rec['baseline']['grouping']} | {wcase}")
            for st, label in (("baseline", "baseline"), ("a3", "3a"),
                              ("b3_ws", "3b ws"), ("b3_wsd", "3b wsd")):
                pass
            row = [("baseline", rec["baseline"]),
                   ("3a", rec["a3"]),
                   ("3b ws", rec["b3"]["ws"]), ("3b wsd", rec["b3"]["wsd"]),
                   ("3c ws", rec["c3"]["ws"]), ("3c wsd", rec["c3"]["wsd"]),
                   ("3d ws", rec["d3"]["ws"]), ("3d wsd", rec["d3"]["wsd"])]
            for label, c in row:
                print(f"   {label:8s} total {c['total_uJ']:8.3f}  syn {c['synaptic_uJ']:.3f} neu {c['neuron_uJ']:.3f} "
                      f"st {c['state_uJ']:.3f} dly {c['delay_read_uJ']:.3f} win {c['window_read_uJ']:.3f} "
                      f"wr {c['weight_read_uJ']:.3f} leak {c['leak_uJ']:.3f} comm {c['comm_uJ']:.3f}")


if __name__ == "__main__":
    main()
