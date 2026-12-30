"""Study 3 Step 1 - baseline energy (clock-driven core, all data in SRAM).

Unit prices (Study 3 Step 2, CACTI 7.0, 45 nm, 360 K, simulated):
    SRAM 8 KB, 64-bit word: read 7.19637 pJ, write 7.39339 pJ,
    leakage 11.0621 mW per 8 KB -> 1.688e-7 W/bit
    E_AC = 0.9 pJ, E_MAC = 4.6 pJ are cited unit prices (same values as in
    Study 1, which cites Dampfhoffer et al. 2023).

Baseline (email 5 Step 1): clock-driven core; weights, delays, spike window,
neuron state all in SRAM, packed in 64-bit words. Two groupings for the
delay/window reads (target-core grouping, (source neuron, target core)
grouping); two weight cases (resident; in SRAM with reuse R = 4, strict
per-synapse: each weight (i,j) is read ceil(u_ij / R) times, where u_ij =
spikes of source neuron i).

Placements:
  delay model (B 2-bit, mix90): hidden2 = the mix90 54-core assignment;
      hidden1 = 256 neurons spread evenly over all 64 cores (4 per core).
  LIF / MC: Study 1 sequential placement (n_total 724 -> 64 cores);
      hidden1 cores 0-31, hidden2 cores 31-62, out cores 62-63.
  state words are rounded per core: sum_c ceil(k_c * d_state / 2).

Weights in SRAM live in the SRAM of the TARGET core: for each (source neuron,
target core) group the k_c weights are packed -> ceil(k_c/2) words per load.

t_inf = (SOP + N*T*d_state) / (64 cores * 2 GHz).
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
N_CORES = 64
R_REUSE = 4

# Study 3 Step 2 unit prices (simulated, CACTI 7.0, 45 nm)
# main: 300 K, itrs-lstp cells (advisor email 6, Item 2)
# sensitivity: 360 K, itrs-hp (results/unit_energies.json)
E_READ = 8.40586            # pJ / 64-bit word read   (8 KB SRAM, 300 K, LSTP)
E_WRITE = 9.00727           # pJ / 64-bit word write  (8 KB SRAM, 300 K, LSTP)
P_LEAK = 0.000192114e-3 / 65536  # W / bit (8 KB bank, 300 K, LSTP) = 2.931e-12

# cited unit prices (same values as Study 1's cited prices)
E_AC = 0.9                  # pJ / synaptic op
E_MAC = 4.6                 # pJ / neuron MAC


def core_floor(n_total, idx, ncores=N_CORES):
    return (np.asarray(idx) * ncores) // n_total


def k_sizes(assign):
    c = np.bincount(np.asarray(assign), minlength=N_CORES)[:N_CORES]
    return c[c > 0]


def group_words(assign):
    """packB: per (source neuron, target core) group, k_c weights -> ceil(k_c/2)."""
    k = k_sizes(assign)
    return int(np.ceil(k / 2).sum())


def s1_assign(hidden, out=20):
    """Study 1 sequential placement (total = 2*hidden + out) on 64 cores."""
    n_total = 2 * hidden + out
    h1 = core_floor(n_total, np.arange(0, hidden))
    h2 = core_floor(n_total, np.arange(hidden, 2 * hidden))
    ot = core_floor(n_total, np.arange(2 * hidden, 2 * hidden + out))
    return h1, h2, ot


def main():
    mix_assign = np.load(
        V2 / "placements" / "placement_k3_mix90pct_cap16_retrained.npz")["assign"]
    assert mix_assign.shape == (256,)

    sc_b2 = np.load(R / "study3_spike_counts_b2_mix90.npz")
    sc_lif = np.load(R / "study3_spike_counts_lif_T100.npz")
    sc_mc = np.load(R / "study3_spike_counts_mc_T100.npz")

    c2 = json.loads((V2 / "results" / "study2b_comm_mix90.json").read_text(
        encoding="utf-8"))
    s1 = json.loads((S1 / "results" / "study1_partA_full.json").read_text(
        encoding="utf-8"))["configs"]["T100_8x8"]["models"]

    b2_comm_unm = c2["B_2bit"]["comm_unmerged_uJ"] / 2264.0
    input_counts = sc_b2["input"]   # the input layer is the same for every model

    # -- delay model (B 2-bit, mix90) placements ------------------------------
    d_h1 = np.arange(256) // 4                     # 64 cores x 4 neurons
    d_h2 = mix_assign                              # 54 cores from the mix90 placement
    d_out = core_floor(532, np.arange(512, 532))   # Study 1 rule: cores 61-63

    # -- LIF / MC placements: Study 1 sequential over 724 neurons, 64 cores ----
    l_h1, l_h2, l_out = s1_assign(352, out=20)
    m_h1, m_h2, m_out = s1_assign(352, out=20)

    models = {
        "delay_model_B2bit": dict(
            weights_bits=5554816, delay_bits=393216,
            window_bits_per_copy=256 * 59, window_cores=d_h2,
            state_bits=16384, N=512, d=1,
            comm_uJ=b2_comm_unm,
            layers=[
                ("input", 256, d_h1, input_counts),
                ("h1", 256, d_h2, sc_b2["h1"]),
                ("h2_rec", 256, d_h2, sc_b2["h2"]),
                ("h2_out", 20, d_out, sc_b2["h2"]),
            ],
        ),
        "LIF": dict(
            weights_bits=6015616, delay_bits=0, window_bits_per_copy=0,
            window_cores=np.array([], dtype=int), state_bits=22528, N=704,
            d=1, comm_uJ=s1["lif"]["components_uJ"]["comm"],
            layers=[
                ("input", 352, l_h1, input_counts),
                ("h1", 352, l_h2, sc_lif["h1"]),
                ("h2_out", 20, l_out, sc_lif["h2"]),
            ],
        ),
        "MC": dict(
            weights_bits=6421120, delay_bits=0, window_bits_per_copy=0,
            window_cores=np.array([], dtype=int), state_bits=180224, N=704,
            d=8, comm_uJ=s1["mc"]["components_uJ"]["comm"],
            layers=[
                ("input", 352, m_h1, input_counts),
                ("h1", 352, m_h2, sc_mc["h1"]),
                ("h2_out", 20, m_out, sc_mc["h2"]),
            ],
        ),
    }

    # all-layer comm (unmerged) from study3_comm_all_layers.py if present
    comm_file = R / "study3_comm_all_layers.json"
    if comm_file.exists():
        cj = json.loads(comm_file.read_text(encoding="utf-8"))
        for nm in models:
            models[nm]["comm_uJ"] = cj[nm]["unmerged"]["comm_uJ"]

    # state copy per core (hidden1 + hidden2), for the per-core state rounding
    def state_k(model):
        if model == "delay_model_B2bit":
            kh2 = np.bincount(mix_assign, minlength=64)[:64]
            return 4 + kh2
        return np.bincount(np.concatenate([l_h1, l_h2]), minlength=64)[:64]

    # delay / window word counts from the mix90 placement (per step, per model)
    k = k_sizes(mix_assign)
    geom = dict(
        k=k.tolist(),
        delay_words_target_per_step=int(np.ceil(256 * k / 10).sum()),
        delay_words_source_per_step=256 * int(np.ceil(6 * k / 64).sum()),
        window_words_target_per_step=int(np.ceil(256 * k / 64).sum()),
        window_words_source_per_step=256 * int(k.size),
    )

    def weight_words(model):
        """packB, strict per-synapse reuse: words per inference."""
        tot = 0.0
        per_layer = {}
        for lname, fanout, assign, counts in model["layers"]:
            wpl = group_words(assign)
            loads = np.ceil(counts / R_REUSE).astype(np.int64)
            w = loads.sum(axis=1) * wpl
            per_layer[lname] = dict(words_per_inference=float(w.mean()),
                                    words_per_load=wpl,
                                    n_src=int(counts.shape[1]),
                                    fanout=fanout,
                                    n_target_cores=int(k_sizes(assign).size))
            tot += w.mean()
        return float(tot), per_layer

    out = {}
    for name, m in models.items():
        # SOP recomputed from the spike counts (fanout per layer)
        sop = sum(f * c.sum(axis=1).mean() for _, f, _, c in m["layers"])
        t_inf_us = (sop + m["N"] * T * m["d"]) / (N_CORES * 2e9) * 1e6

        syn = sop * E_AC / 1e6
        neu = m["N"] * T * m["d"] * E_MAC / 1e6
        kc = state_k(name)
        state_words_step = int(np.ceil(kc * m["d"] / 2).sum())
        st = state_words_step * T * (E_READ + E_WRITE) / 1e6

        dly_uJ = win_uJ = 0.0
        if name == "delay_model_B2bit":
            dly_uJ = dict(
                target_group=geom["delay_words_target_per_step"] * T * E_READ / 1e6,
                source_group=geom["delay_words_source_per_step"] * T * E_READ / 1e6,
            )
            win_uJ = dict(
                target_group=geom["window_words_target_per_step"] * T * E_READ / 1e6,
                source_group=geom["window_words_source_per_step"] * T * E_READ / 1e6,
            )

        w_sram, per_layer = weight_words(m)

        groupings = ["target_group", "source_group"]
        for gname in groupings:
            a = (dly_uJ[gname] if name == "delay_model_B2bit" else 0.0)
            b = (win_uJ[gname] if name == "delay_model_B2bit" else 0.0)
            # weights are stored in BOTH weight cases; the two cases differ only
            # in the weight read energy (advisor email 6, Item 2.3)
            cases = {
                "resident": dict(weight_read_uJ=0.0,
                                 weight_bits=m["weights_bits"]),
                "sram_r4": dict(weight_read_uJ=w_sram * E_READ / 1e6,
                                weight_words_per_inference=w_sram,
                                weight_bits=m["weights_bits"],
                                per_layer=per_layer),
            }
            for cname, c in cases.items():
                nwindow = len(np.unique(m["window_cores"]))
                state_delay_window_bits = (
                    m["state_bits"] + m["delay_bits"]
                    + m["window_bits_per_copy"] * nwindow)
                bits = state_delay_window_bits + c["weight_bits"]
                leak_sram = state_delay_window_bits * P_LEAK * t_inf_us
                leak_weights = c["weight_bits"] * P_LEAK * t_inf_us
                leak = leak_sram + leak_weights
                total = syn + neu + st + a + b + c["weight_read_uJ"] + leak \
                    + m["comm_uJ"]
                key = f"{name}|{gname}|{cname}"
                rec = dict(
                    model=name, grouping=gname, weight_case=cname,
                    synaptic_uJ=syn, neuron_uJ=neu, state_uJ=st,
                    delay_read_uJ=a, window_read_uJ=b,
                    weight_read_uJ=c["weight_read_uJ"],
                    leak_sram_uJ=leak_sram, weight_leak_uJ=leak_weights,
                    leak_uJ=leak, comm_uJ=m["comm_uJ"],
                    total_uJ=total, bits=bits,
                    weight_bits=c["weight_bits"],
                    state_words_per_step=state_words_step,
                    t_inf_us=t_inf_us, sop=sop,
                )
                for kk in ("weight_words_per_inference", "per_layer"):
                    if kk in c:
                        rec[kk] = c[kk]
                out[key] = rec

    out["_notes"] = {
        "step": "Study 3 Step 1 baseline (clock-driven core, SRAM, 64-bit packing)",
        "placement": "delay model: hidden2 = mix90 (54 cores), hidden1 = 64 cores x 4 neurons, out = Study 1 rule (cores 61-63); LIF/MC: Study 1 sequential placement (n_total 724, 64 cores)",
        "window": "one copy per hidden2 target core (54 x 15,104 bit = 815,616 bit)",
        "state": "clock-driven; 32-bit states, 2 per 64-bit word; per-core rounding sum_c ceil(k_c*d/2) = 271 (delay) / 373 (LIF) / 2816 (MC) words per step",
        "unit_prices": {
            "main": "CACTI 7.0, 45 nm, 300 K, itrs-lstp cells (simulated)",
            "sram_read_pJ": E_READ, "sram_write_pJ": E_WRITE,
            "sram_leak_W_per_bit": P_LEAK,
            "E_AC_pJ": E_AC, "E_MAC_pJ": E_MAC,
            "sensitivity": "360 K, itrs-hp: SRAM read 7.19637 / write 7.39339 pJ, leak 11.0621 mW per 8 KB (see results/unit_energies.json)",
        },
        "sop": "recomputed from the per-neuron spike counts of this run",
        "t_inf": "recomputed as (SOP + N*T*d_state) / (64 cores x 2 GHz)",
        "weight_case_resident": "weights stored (their leakage is included, reported separately as weight_leak_uJ); no weight read energy",
        "weight_case_sram_r4": "weights stored; strict per-synapse reuse: each weight (i,j) read ceil(u_i/4) times, u_i = spikes of source neuron i; R=4; both cases differ only in the weight read",
        "weight_packing": "packB only: per (source neuron, target core) group, k_c weights -> ceil(k_c/2) words per load (cross-core packing not allowed)",
        "baseline_delay": "per-synapse 6-bit table, 393,216 bit (B2's D+residual expanded); word counts from the mix90 k distribution",
        "delay_window_words": geom,
        "comm": "baseline = unmerged packets, all layers (hidden1 + hidden2, Study 1 fanout semantics, from results/study3_comm_all_layers.json); 3d = merged packets with the same layer coverage",
    }

    dst = R / "study3_baseline.json"
    dst.write_text(json.dumps(out, indent=2), encoding="utf-8")
    print("wrote", dst)
    print("state words/step:", {n: out[f"{n}|target_group|resident"]["state_words_per_step"] for n in models})
    print("t_inf:", {n: round(out[f"{n}|target_group|resident"]["t_inf_us"], 2) for n in models})
    print("weight words:", {n: round(out[f"{n}|target_group|sram_r4"]["weight_words_per_inference"]) for n in models})

    for name in models:
        for gname in ("target_group", "source_group"):
            for cname in ("resident", "sram_r4"):
                v = out[f"{name}|{gname}|{cname}"]
                print(f"%-9s %-12s %-8s syn %.3f neu %.3f st %.3f dly %7.3f "
                      f"win %6.3f wr %6.3f leakS %.6f wleak %.6f comm %.3f "
                      "TOTAL %8.3f"
                      % (name, gname, cname, v["synaptic_uJ"], v["neuron_uJ"],
                         v["state_uJ"], v["delay_read_uJ"], v["window_read_uJ"],
                         v["weight_read_uJ"], v["leak_sram_uJ"],
                         v["weight_leak_uJ"], v["comm_uJ"], v["total_uJ"]))


if __name__ == "__main__":
    main()
