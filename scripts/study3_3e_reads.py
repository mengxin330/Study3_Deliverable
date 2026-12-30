"""Study 3 step 3e: per-core, per-time-step read accounting for methods a and b.

Rules (advisor email 6 Item 3 + agreed conventions):
  - 54 target cores = all hidden2 cores, including the source core itself
    (the local hidden2->hidden2 connections still go through the delay
    mechanism; only the *packet* count excludes self and stays 53).
  - delay reads and window reads are packed separately (no shared word).
  - delay reads and queue entries are packed separately (no shared word).
  - every count is rounded per (core, time step).

Data: h2 spike trains (Study 2B B_2bit mix90, 2264 x 100 x 256), mix90
placement, D table (results/study3_3e_D_mix90.npy).

Writes results/study3_3e_reads.npz (arrays T x 54, per inference) and
results/study3_3e_reads.json (sums).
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
    assign = np.load(V2 / "placements" /
                     "placement_k3_mix90pct_cap16_retrained.npz")["assign"]
    used = np.unique(assign)
    NC = len(used)
    k = np.array([(assign == c).sum() for c in used])
    assert NC == 54 and k.sum() == 256

    # ---- method a: clock-driven, same every time step ----------------------
    a_D = np.full((T, NC), np.ceil(NC * 6 / 64), dtype=np.int64)      # src D
    a_win = np.tile(np.ceil(NC * k / 64).astype(np.int64), (T, 1))    # src window
    a_resid = np.tile(np.ceil(256 * k * 2 / 64).astype(np.int64), (T, 1))
    a_reswin = np.tile(np.ceil(256 * k / 64).astype(np.int64), (T, 1))

    # ---- method b: time queue, from the real spike trains -----------------
    z = np.load(V2 / "spikes" / "spikes_B_2bit_mix90_T100.npz")
    H2 = np.zeros((NS, T, N_H2), dtype=bool)
    H2[z["sample"].astype(int), z["time_step"].astype(int),
       z["neuron"].astype(int)] = True
    D = np.load(R / "main" / "study3_3e_D_mix90.npy")          # [target, source]

    b_qwrite = np.zeros((T, NC), dtype=np.float64)
    b_qread = np.zeros((T, NC), dtype=np.float64)
    entries_w = entries_r = 0.0
    peak = []
    for si in range(NS):
        for ci, s in enumerate(used):
            spk = H2[si][:, assign == s].sum(1).astype(np.float64)
            if spk.sum() == 0:
                continue
            ew = spk * NC                       # 54 targets (incl. self)
            ww = np.ceil(ew / 4)
            er = np.zeros(T)
            for c in used:                      # incl. self
                o = 1 + int(D[c, s])
                if o < T:
                    er[o:] += spk[:T - o]
            wr = np.ceil(er / 4)
            b_qwrite[:, ci] += ww
            b_qread[:, ci] += wr
            entries_w += ew.sum()
            entries_r += er.sum()
            peak.append(float((np.cumsum(ew) - np.cumsum(er)).max()))

    b_qwrite /= NS
    b_qread /= NS
    peak = np.asarray(peak)
    out = {
        "nsamples": NS, "T": T, "cores": NC,
        "target_cores_delay_mechanism": int(NC),
        "target_cores_packets": int(NC - 1),
        "a_per_step_per_core": {
            "src_D": int(np.ceil(NC * 6 / 64)),
            "src_window_words_total_per_step": int(a_win[0].sum()),
            "tgt_residual_words_total_per_step": int(a_resid[0].sum()),
            "tgt_residual_window_words_total_per_step": int(a_reswin[0].sum()),
        },
        "a_total_words_per_inference": {
            "src_D": float(a_D.sum()),
            "src_window": float(a_win.sum()),
            "tgt_residual": float(a_resid.sum()),
            "tgt_residual_window": float(a_reswin.sum()),
            "total": float(a_D.sum() + a_win.sum() + a_resid.sum()
                           + a_reswin.sum()),
        },
        "b_total_words_per_inference": {
            "queue_write": float(b_qwrite.sum()),
            "queue_read": float(b_qread.sum()),
            "queue_write_plus_read": float(b_qwrite.sum() + b_qread.sum()),
            "src_D": float(a_D.sum()),
            "tgt_residual": float(a_resid.sum()),
            "tgt_residual_window": float(a_reswin.sum()),
            "total": float(b_qwrite.sum() + b_qread.sum() + a_D.sum()
                           + a_resid.sum() + a_reswin.sum()),
        },
        "b_entries_per_inference": {
            "written": float(entries_w / NS), "read": float(entries_r / NS),
        },
        "b_queue_peak_entries": {
            "max": float(peak.max()), "mean": float(peak.mean()),
            "max_words": float(np.ceil(peak.max() / 4)),
        },
        "_notes": {
            "timing": "send = t0 + 1 + D[target, source]; residual 0..3 at target",
            "packing": "delay reads and window reads packed separately; delay reads and queue entries packed separately; ceil per (core, step)",
            "targets": "54 for the delay mechanism (incl. source core itself); 53 for packets (self = no packet, comm unchanged)",
            "method_b_data": "real h2 spike trains, per sample/source core/step; source D read is clock-driven (per step per core, 6 words)",
            "method_a_data": "clock-driven; every time step identical, values per core from the real k_c",
        },
    }
    np.savez_compressed(R / "main" / "study3_3e_reads.npz",
                        core_ids=used, k=k,
                        a_D=a_D, a_win=a_win, a_resid=a_resid, a_reswin=a_reswin,
                        b_qwrite=b_qwrite, b_qread=b_qread)
    (R / "main" / "study3_3e_reads.json").write_text(
        json.dumps(out, indent=2), encoding="utf-8")
    print(json.dumps(out, indent=1))


if __name__ == "__main__":
    main()
