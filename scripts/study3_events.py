"""Study 3: 3c event counts (updates) and 3d merged comm for LIF/MC.

3c event = a neuron receives at least one arriving spike at that step (and the
weight of the connection is non-zero; all weights of the three models are
non-zero, checked separately).
  delay model (B 2-bit, mix90):
    hidden1: any input spike at t -> all 256 hidden1 neurons update
    hidden2: any hidden1 spike at t (feedforward) OR a hidden2 spike arrives,
             arrival time = t0 + 1 + d_ij  (d from effective_delays(), row i =
             target, col j = source)
  LIF / MC:
    hidden1: any input spike at t -> all 352 hidden1 neurons update
    hidden2: any hidden1 spike at t -> all 352 hidden2 neurons update

3d merged packets for LIF/MC follow the Study 2B rule on the Study 1 8x8
placement: one packet per (sample, step, source core with >=1 hidden2 spike)
to each other core that holds hidden2 neurons.

Writes results/study3_events.json
"""
import json
import pathlib

import numpy as np

HERE = pathlib.Path(__file__).resolve().parent
ROOT = HERE.parent
S1 = ROOT.parent / "Study1_Deliverable_v2"
V2 = ROOT.parent / "Study2_Deliverable_V2"
R = ROOT / "results"

T = 100
NS = 2264
N_CORES = 64
E_HOP = 3.5   # pJ


def manhattan_8x8(a, b):
    return abs(a // 8 - b // 8) + abs(a % 8 - b % 8)


def seq_core(neuron_global, n_total, ncores=64):
    return (neuron_global * ncores) // n_total


def main():
    anyb = np.load(R / "study3_any_spikes_b2_mix90.npz")
    input_any = anyb["input_any"]                    # (2264, 100) bool
    h1_any_b2 = anyb["h1_any"]                       # (2264, 100) bool
    delays = anyb["delays"].astype(np.int32)         # (256, 256): [target, source]
    assert input_any.shape == (NS, T), input_any.shape
    assert h1_any_b2.shape == (NS, T), h1_any_b2.shape
    assert delays.shape == (256, 256) and input_any.dtype == bool

    # hidden2 spikes of the B 2-bit model (per sample, step, neuron)
    z = np.load(V2 / "spikes" / "spikes_B_2bit_mix90_T100.npz")
    s = z["sample"].astype(np.int64)
    tstep = z["time_step"].astype(np.int64)
    neu = z["neuron"].astype(np.int64)
    assert z["layer"].astype(int).min() == 1
    H2 = np.zeros((NS, T, 256), dtype=bool)
    H2[s, tstep, neu] = True

    # ---- 3c events: delay model --------------------------------------------
    # arrival[t, i] = any source j spiked at t0 with t = t0 + 1 + d[i, j]
    ev_h1 = 256.0 * input_any.sum(axis=1)
    ev_h2 = np.zeros(NS, dtype=np.int64)
    upd_h1 = (256 * input_any).astype(np.uint16)     # (NS, T) neurons updated
    upd_h2 = np.zeros((NS, T), dtype=np.uint16)

    # per-core state words: delay hidden1 = 64 cores x 4; hidden2 = mix90
    mix_assign = np.load(
        V2 / "placements" / "placement_k3_mix90pct_cap16_retrained.npz")["assign"]
    state_words_delay = np.zeros((NS, T), dtype=np.int32)
    for si in range(NS):
        arr = np.zeros((T, 256), dtype=bool)
        tt, jj = np.nonzero(H2[si])                  # source neuron j at t0
        # delay column j -> target delays over i
        for t0, j in zip(tt, jj):
            tarr = t0 + 1 + delays[:, j]
            ok = tarr < T
            arr[tarr[ok], np.arange(256)[ok]] = True
        upd = arr | h1_any_b2[si][:, None]
        ev_h2[si] = upd.sum()
        upd_h2[si] = upd.sum(axis=1)
        h2c = np.zeros((T, N_CORES), dtype=np.int32)
        for t in range(T):
            h2c[t] = np.bincount(mix_assign, weights=upd[t], minlength=N_CORES)
        u = h2c + 4 * input_any[si][:, None]          # h1: 4 neurons on each core
        state_words_delay[si] = np.ceil(u * 1 / 2).sum(axis=1)
    delay_events = float((ev_h1 + ev_h2).mean())
    delay_events_h1 = float(ev_h1.mean())
    delay_events_h2 = float(ev_h2.mean())

    # ---- 3c events: LIF / MC ------------------------------------------------
    e = dict()
    upd_arrays = {"delay_model_B2bit": (upd_h1.astype(np.int32)
                                       + upd_h2.astype(np.int32)).astype(np.uint16)}
    state_words_perstep = {"delay_model_B2bit": state_words_delay}
    h1_core = (np.arange(352) * 64) // 724
    h2_core = (np.arange(352, 704) * 64) // 724
    k_h1c = np.bincount(h1_core, minlength=64)[:64]
    k_h2c = np.bincount(h2_core, minlength=64)[:64]
    for name, fn in (("LIF", "spikes_lif_T100.npz"),
                     ("MC", "spikes_mc_T100.npz")):
        zz = np.load(S1 / "checkpoints" / "spikes" / fn)
        ss = zz["sample"].astype(np.int64)
        tt = zz["time_step"].astype(np.int64)
        ly = zz["layer"].astype(np.int64)
        nn = zz["neuron"].astype(np.int64)
        h1 = np.zeros((NS, T), dtype=bool)
        m = ly == 0
        h1[ss[m], tt[m]] = True
        h2_any = np.zeros((NS, T), dtype=bool)
        m2 = ly == 1
        h2_any[ss[m2], tt[m2]] = True
        e[name] = dict(
            h1_events=352.0 * float(input_any.sum(axis=1).mean()),
            h2_events=352.0 * float(h1.sum(axis=1).mean()),
        )
        e[name]["events"] = e[name]["h1_events"] + e[name]["h2_events"]
        upd_arrays[name] = (352 * input_any.astype(np.int32)
                            + 352 * h1.astype(np.int32)).astype(np.uint16)
        d = 1 if name == "LIF" else 8
        u = (k_h1c[None, None, :] * input_any[:, :, None].astype(np.int32)
             + k_h2c[None, None, :] * h1[:, :, None].astype(np.int32))
        state_words_perstep[name] = np.ceil(u * d / 2).sum(axis=2).astype(np.int32)
    np.savez_compressed(R / "study3_events_perstep.npz", **upd_arrays)
    np.savez_compressed(R / "study3_state_words_perstep.npz",
                        **state_words_perstep)

    # ---- 3d merged comm for LIF/MC (Study 2B rule, Study 1 8x8 placement) --
    n_total = 2 * 352 + 20
    hid2 = np.arange(352, 704)
    h2_core = seq_core(hid2, n_total, 64)            # core of each hidden2 neuron
    used = np.unique(h2_core)
    dist_sum = np.array([
        sum(manhattan_8x8(c, d) for d in used if d != c) for c in range(64)
    ])
    comm = {}
    for name, fn in (("LIF", "spikes_lif_T100.npz"),
                     ("MC", "spikes_mc_T100.npz")):
        zz = np.load(S1 / "checkpoints" / "spikes" / fn)
        ss = zz["sample"].astype(np.int64)
        tt = zz["time_step"].astype(np.int64)
        ly = zz["layer"].astype(np.int64)
        nn = zz["neuron"].astype(np.int64)
        m = ly == 1
        src = h2_core[nn[m]]                        # source core of each spike
        # group key = sample * T + t; add one per (step, source core)
        keys = ss[m] * T + tt[m]
        pair = np.unique(keys * 64 + src)
        groups = pair.size
        src_cores = (pair % 64).astype(int)
        hops = int(dist_sum[src_cores].sum())
        n_used = len(used)
        packets = int(groups) * (n_used - 1)
        comm[name] = dict(
            groups=int(groups), packets=packets, hops=int(hops),
            comm_merged_uJ=hops * E_HOP / 1e6 / NS,
            used_cores=int(n_used),
        )

    out = {
        "delay_model_B2bit": dict(
            events=delay_events, events_h1=delay_events_h1,
            events_h2=delay_events_h2,
            state_words_per_inference=float(state_words_delay.sum(axis=1).mean()),
            baseline_updates=512.0 * T,
            saved_fraction=1 - delay_events / (512.0 * T),
        ),
        "LIF": dict(e["LIF"], baseline_updates=704.0 * T,
                    state_words_per_inference=float(
                        state_words_perstep["LIF"].sum(axis=1).mean()),
                    saved_fraction=1 - e["LIF"]["events"] / (704.0 * T)),
        "MC": dict(e["MC"], baseline_updates=704.0 * T,
                   state_words_per_inference=float(
                       state_words_perstep["MC"].sum(axis=1).mean()),
                   saved_fraction=1 - e["MC"]["events"] / (704.0 * T)),
        "merged_comm_LIF_MC": comm,
        "notes": {
            "3c": "event = neuron receives >=1 arriving spike (weights of all connections are non-zero); closed-form decay cost not counted",
            "delay arrival": "t0 + 1 + d_ij, d from effective_delays() (row i target, col j source)",
            "state words": "per-core rounding: sum_c ceil(u_c(t)*d_state/2) with the placements of study3_baseline.py",
            "3d LIF/MC": "Study 2B merged rule on the Study 1 8x8 sequential placement (n_total 724); one packet per (sample, step, source core with >=1 hidden2 spike) to each other hidden2-holding core",
        },
    }
    (R / "study3_events.json").write_text(json.dumps(out, indent=2), encoding="utf-8")
    print(json.dumps(out, indent=2))


if __name__ == "__main__":
    main()

