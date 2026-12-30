"""Study 3 step 3e: per-time-step accounting of the source-side time queue (method b).

Data (all real):
  - hidden2 spike trains per sample / step / neuron:
    Study2_Deliverable_V2/spikes/spikes_B_2bit_mix90_T100.npz (sparse)
  - mix90 placement: Study2_Deliverable_V2/placements/placement_k3_mix90pct_cap16_retrained.npz
  - core-pair delay table D (64 x 64, 6 bit): results/study3_3e_D_mix90.npy
    (extracted from the B_2bit mix90 checkpoint: layers.7 recurrent_delays, rounded)

Queue model (advisor email 6, Item 3, method b):
  - an entry is 14 bit = source neuron (8 bit) + target core (6 bit)
  - 4 entries per 64-bit word
  - one time queue per source core; a spike of source core s at step t0 writes one
    entry for every hidden2 core c (54 targets, including the source core itself:
    the local connections still go through the delay mechanism),
    sent at t0 + 1 + D[target c, source s]
  - words written at (sample, source core, step) = ceil(entries / 4)
  - words read at (sample, source core, step) = ceil(due entries / 4)

Writes results/study3_3e_queue.json.
"""
import json
import pathlib

import numpy as np

HERE = pathlib.Path(__file__).resolve().parent
ROOT = HERE.parent
V2 = ROOT.parent / "Study2_Deliverable_V2"
R = ROOT / "results"

NS = 2264
T = 100
N_H2 = 256


def main():
    z = np.load(V2 / "spikes" / "spikes_B_2bit_mix90_T100.npz")
    H2 = np.zeros((NS, T, N_H2), dtype=bool)
    H2[z["sample"].astype(int), z["time_step"].astype(int),
       z["neuron"].astype(int)] = True

    assign = np.load(V2 / "placements" /
                     "placement_k3_mix90pct_cap16_retrained.npz")["assign"]
    used = np.unique(assign)
    D = np.load(R / "main" / "study3_3e_D_mix90.npy")          # [target, source]

    tot_w = 0.0
    tot_r = 0.0
    tot_ew = 0.0
    tot_er = 0.0
    peak_per_core = []                 # (sample, core) peak pending entries
    per_step_w = np.zeros(T)
    per_step_r = np.zeros(T)
    n_nonzero_w = 0
    n_nonzero_r = 0
    peak_by_core = np.zeros(64)

    for si in range(NS):
        for s in used:
            spk = H2[si][:, assign == s].sum(1).astype(np.float64)   # (T,)
            if spk.sum() == 0:
                continue
            tgt = used                       # 54 targets incl. self
            ew = spk * len(tgt)
            ww = np.ceil(ew / 4)
            er = np.zeros(T)
            for c in tgt:
                o = 1 + int(D[c, s])
                if o < T:
                    er[o:] += spk[:T - o]
            wr = np.ceil(er / 4)

            tot_w += ww.sum()
            tot_r += wr.sum()
            tot_ew += ew.sum()
            tot_er += er.sum()
            n_nonzero_w += int((ww > 0).sum())
            n_nonzero_r += int((wr > 0).sum())
            per_step_w += ww
            per_step_r += wr
            pend = np.cumsum(ew) - np.cumsum(er)
            peak_per_core.append(float(pend.max()))
            peak_by_core[s] = max(peak_by_core[s], float(pend.max()))

    peak_per_core = np.asarray(peak_per_core)
    out = {
        "nsamples": NS, "T": T,
        "source_cores": int(len(used)),
        "targets_per_source": int(len(used)),
        "entry_bits": 14, "entries_per_word": 4,
        "entries_written_per_inference": float(tot_ew / NS),
        "entries_read_per_inference": float(tot_er / NS),
        "words_written_per_inference": float(tot_w / NS),
        "words_read_per_inference": float(tot_r / NS),
        "words_write_plus_read_per_inference": float((tot_w + tot_r) / NS),
        "nonempty_write_steps_per_inference": float(n_nonzero_w / NS),
        "nonempty_read_steps_per_inference": float(n_nonzero_r / NS),
        "queue_peak_entries_per_core_sample_max": float(peak_per_core.max()),
        "queue_peak_entries_mean": float(peak_per_core.mean()),
        "queue_peak_words_max": float(np.ceil(peak_per_core.max() / 4)),
        "words_written_per_step_mean": float(per_step_w.sum() / NS / T),
        "words_read_per_step_mean": float(per_step_r.sum() / NS / T),
        "per_step_words_written": [float(x / NS) for x in per_step_w],
        "per_step_words_read": [float(x / NS) for x in per_step_r],
        "_notes": {
            "data": "h2 spike trains from Study2B B_2bit mix90 spikes npz; D from checkpoint layers.7.recurrent_delays rounded",
            "timing": "arrival = t0 + 1 + D[target_core, source_core] (model convention); residual 0..3 is handled at the target core",
            "writes_reads": "writes counted at the spike step; reads counted at the send step; both rounded per (sample, source core, step)",
            "target_count": "54 = all hidden2 cores incl. self (delay mechanism); packets stay 53 (self = local)",
            "queue_size": "peak pending entries per (sample, source core) over the whole inference",
        },
    }
    (R / "main" / "study3_3e_queue.json").write_text(
        json.dumps(out, indent=2), encoding="utf-8")
    np.save(R / "main" / "study3_3e_queue_peak.npy",
            peak_by_core.astype(np.float64))
    print({k: round(v, 2) if isinstance(v, float) else v
           for k, v in out.items() if not isinstance(v, list) and k != "_notes"})
    print("wrote", R / "main" / "study3_3e_queue.json")


if __name__ == "__main__":
    main()
