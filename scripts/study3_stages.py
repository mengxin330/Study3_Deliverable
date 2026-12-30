"""Study 3: cumulative stages baseline -> 3a -> 3b -> 3c -> 3d -> 3e.

3a core-pair delays (B 2-bit), 3b fast tier (ws = window+state in RF; wsd =
+ B2 delay table in RF), 3c event-triggered updates, 3d merged packets,
3e source-side delay (method a = source window queried at offset D; method b
= 14-bit-entry time queue, 54 targets incl. self; method a is cheaper and is
used; method b is reported as a comparison in the notes).

Prices (main): CACTI 7.0, 45 nm, 300 K, itrs-lstp cells (advisor email 6,
Item 2):
  SRAM read 8.40586 / write 9.00727 pJ per 64-bit word, leak 2.931e-12 W/bit
  RF   read 1.65919 / write 1.82097 pJ per 64-bit word, leak 6.58888e-9 W
       per 256 B bank
Weights are stored in both weight cases; the two cases differ only in the
weight read; the weight leakage is a separate line (weight_leak_uJ).
D table after 3a: only the 54 x 54 entries used by the hidden2 cores.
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
NCORES = 54
NS = 2264

# main unit prices: 300 K, itrs-lstp (CACTI, simulated)
E_READ = 8.40586
E_WRITE = 9.00727
RF_READ = 1.65919
RF_WRITE = 1.82097
P_LEAK = 0.000192114e-3 / 65536       # W/bit, 8 KB SRAM at 300 K LSTP
RF_LEAK = 6.58888e-6 * 1e-3           # W per 256 B RF bank at 300 K LSTP
RF_BITS = 2048

E_AC = 0.9
E_MAC = 4.6
E_HOP = 3.5

# per-model bit inventory (baseline delay = per-synapse 393,216 bit;
# model B 2-bit delay = 54x54xD x6 + 65,536 x 2 residual = 148,568 bit)
BITS = {
    "delay_model_B2bit": dict(state=16384, delay_base=393216, delay_b2=148568,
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

TERM_KEYS = ("synaptic_uJ", "neuron_uJ", "state_uJ", "delay_read_uJ",
             "window_read_uJ", "weight_read_uJ", "leak_sram_uJ",
             "weight_leak_uJ", "leak_rf_uJ", "comm_uJ")


def total_of(c):
    return sum(c[k] for k in TERM_KEYS)


def leak_fields(sram_bits_nonweight, weight_bits, rf_banks, t_inf):
    ls = sram_bits_nonweight * P_LEAK * t_inf
    lw = weight_bits * P_LEAK * t_inf
    lr = rf_banks * RF_LEAK * t_inf
    return dict(leak_sram_uJ=ls, weight_leak_uJ=lw, leak_rf_uJ=lr,
                leak_uJ=ls + lw + lr)


def rf_counts(mix_assign):
    """Pre-3e RF counts (window copy = full 15,104 bit at each of 54 cores)."""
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


def rf_counts_3e(mix_assign, pcmax):
    """3e RF banks. method a: state + source window + residual window (+delay);
    method b: same but the source window is replaced by the time queue."""
    kh2 = np.bincount(mix_assign, minlength=64)[:64]
    kh1 = np.bincount(np.arange(256) // 4, minlength=64)[:64]
    st = 32 * (kh1 + kh2)
    srcwin = 59 * kh2
    reswin = np.where(kh2 > 0, 1024, 0)
    delay = np.where(kh2 > 0, 512 * kh2 + 54 * 6, 0)
    qbits = np.ceil(pcmax * 14 / 64) * 64

    def banks(bits):
        return int(np.ceil(bits / RF_BITS).sum())

    return {
        "a": dict(wsd=banks(st + srcwin + reswin + delay),
                  ws=banks(st + srcwin + reswin)),
        "b": dict(wsd=banks(st + qbits + reswin + delay),
                  ws=banks(st + qbits + reswin)),
        "queue_bits": int(qbits.sum()),
        "queue_words": int((qbits // 64).sum()),
        "source_window_bits": int(srcwin.sum()),
        "residual_window_bits": int(reswin.sum()),
    }


def main():
    base = json.loads((R / "study3_baseline.json").read_text(encoding="utf-8"))
    ev = json.loads((R / "study3_events.json").read_text(encoding="utf-8"))
    perstep = np.load(R / "study3_events_perstep.npz")
    swp = np.load(R / "study3_state_words_perstep.npz")
    cj_all = json.loads((R / "study3_comm_all_layers.json").read_text(
        encoding="utf-8"))
    e3r = json.loads((R / "main" / "study3_3e_reads.json").read_text(
        encoding="utf-8"))
    pcmax = np.load(R / "main" / "study3_3e_queue_peak.npy")

    mix_assign = np.load(
        V2 / "placements" / "placement_k3_mix90pct_cap16_retrained.npz")["assign"]
    rfc = rf_counts(mix_assign)
    rfc3 = rf_counts_3e(mix_assign, pcmax)

    # 3e read words per inference (all verified in study3_3e_reads.json)
    e3a = e3r["a_total_words_per_inference"]
    e3b = e3r["b_total_words_per_inference"]
    e3a_delay_words = e3a["src_D"] + e3a["tgt_residual"]
    e3a_window_words = e3a["src_window"] + e3a["tgt_residual_window"]
    e3b_delay_words = e3b["src_D"] + e3b["tgt_residual"]
    e3b_window_words = e3b["tgt_residual_window"]
    e3b_queue_words = e3b["queue_write_plus_read"]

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

        upd = perstep[model].astype(np.int64)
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
            weight_bits = b["weights"]
            wread = v["weight_read_uJ"]

            syn = v["synaptic_uJ"]
            neu = v["neuron_uJ"]
            state = v["state_uJ"]
            dly = v["delay_read_uJ"]
            win = v["window_read_uJ"]
            comm = v["comm_uJ"]
            windows_all = b["window_copy"] * b["n_copies"]
            db = b["delay_b2"] if model == "delay_model_B2bit" else 0

            a3 = dict(synaptic_uJ=syn, neuron_uJ=neu, state_uJ=state,
                      delay_read_uJ=dly, window_read_uJ=win,
                      weight_read_uJ=wread, comm_uJ=comm)
            # --- 3a: core-pair delays (B 2-bit) -----------------------------
            if model == "delay_model_B2bit":
                a3["delay_read_uJ"] = B2_DELAY_WORDS[grouping] * E_READ / 1e6
            # all state / delay / window in SRAM, weights in SRAM
            sram_nonweight = b["state"] + db + windows_all
            a3.update(leak_fields(sram_nonweight, weight_bits, 0, t_inf))
            a3["total_uJ"] = total_of(a3)
            a3.update(dict(delay_bits=db, bits_sram=sram_nonweight + weight_bits,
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
                sram_bits = 0 if delay_in_rf else db
                rf_n = rfc[model][variant]
                c.update(leak_fields(sram_bits, weight_bits, rf_n, t_inf))
                c["total_uJ"] = total_of(c)
                c.update(dict(rf_count=rf_n, sram_bits=sram_bits + weight_bits,
                              rf_bits=rf_n * RF_BITS))
                b3[variant] = c

            # --- 3c: event-triggered updates --------------------------------
            c3 = {}
            for variant in ("ws", "wsd"):
                c = dict(b3[variant])
                c["neuron_uJ"] = ev_updates * d * E_MAC / 1e6
                c["state_uJ"] = ev_state_words * (RF_READ + RF_WRITE) / 1e6
                c["total_uJ"] = total_of(c)
                c.update(dict(events=ev_updates, state_words=ev_state_words))
                c3[variant] = c

            # --- 3d: merged packets -----------------------------------------
            d3 = {}
            cm = cj_all[model]["merged"]["comm_uJ"]
            for variant in ("ws", "wsd"):
                c = dict(c3[variant])
                c["comm_uJ"] = cm
                c["total_uJ"] = total_of(c)
                d3[variant] = c

            # --- 3e: source-side delay (method a main; b in notes) ----------
            e3 = {}
            if model == "delay_model_B2bit":
                for variant in ("ws", "wsd"):
                    c = dict(d3[variant])
                    delay_in_rf = (variant == "wsd")
                    c["delay_read_uJ"] = e3a_delay_words * (
                        RF_READ if delay_in_rf else E_READ) / 1e6
                    c["window_read_uJ"] = e3a_window_words * RF_READ / 1e6
                    sram_bits = 0 if delay_in_rf else db
                    rf_n = rfc3["a"][variant]
                    c.update(leak_fields(sram_bits, weight_bits, rf_n, t_inf))
                    c["total_uJ"] = total_of(c)
                    c.update(dict(
                        rf_count=rf_n, sram_bits=sram_bits + weight_bits,
                        rf_bits=rf_n * RF_BITS,
                        window_bits=rfc3["source_window_bits"]
                        + rfc3["residual_window_bits"],
                        delay_bits=db,
                        queue_words=0,
                        method="a (source window at offset D + residual window)",
                    ))
                    e3[variant] = c
                # method b comparison (wsd only): same total derived from the
                # same c3/state, queue reads at RF price
                for variant in ("ws", "wsd"):
                    cb = dict(d3[variant])
                    delay_in_rf = (variant == "wsd")
                    cb["delay_read_uJ"] = e3b_delay_words * (
                        RF_READ if delay_in_rf else E_READ) / 1e6
                    cb["window_read_uJ"] = e3b_window_words * RF_READ / 1e6
                    cb["queue_uJ"] = e3b_queue_words * RF_READ / 1e6
                    sram_bits = 0 if delay_in_rf else db
                    rf_nb = rfc3["b"][variant]
                    cb.update(leak_fields(sram_bits, weight_bits, rf_nb, t_inf))
                    cb["total_uJ"] = total_of(cb) + cb["queue_uJ"]
                    cb.update(dict(
                        rf_count=rf_nb, sram_bits=sram_bits + weight_bits,
                        rf_bits=rf_nb * RF_BITS,
                        delay_bits=db,
                        queue_words=rfc3["queue_words"],
                        method="b (time queue, 14-bit entry, 4/word)",
                    ))
                    e3["b_" + variant] = cb
            else:
                for variant in ("ws", "wsd"):
                    e3[variant] = dict(d3[variant])

            stages_out[f"{model}|{grouping}|{wcase}"] = dict(
                baseline=v, a3=a3, b3=b3, c3=c3, d3=d3, e3=e3)

    stages_out["_notes"] = {
        "step": "Study 3 cumulative: baseline -> 3a -> 3b (ws/wsd) -> 3c -> 3d -> 3e (new)",
        "placement": "delay: hidden1 64 cores x 4, hidden2 mix90 (54), out 61-63; LIF/MC: Study 1 sequential (724 neurons, 64 cores)",
        "unit_prices": "CACTI 7.0, 45 nm, 300 K, itrs-lstp (simulated): SRAM 8.40586/9.00727 pJ per 64-bit word, leak 2.931e-12 W/bit; RF 1.65919/1.82097 pJ per word, leak 6.58888e-9 W per 256 B bank. Sensitivity 360 K hp: SRAM 7.19637/7.39339 pJ, leak 1.688e-7 W/bit; RF 1.39656/1.50818 pJ, leak 0.383067 mW per bank.",
        "weights": "stored in both weight cases (leak counted, separate weight_leak_uJ line); the two cases differ only in weight_read_uJ (resident = 0; sram_r4 = strict per-synapse R=4, target-core SRAM)",
        "3a": "delay table -> B 2-bit: D 54x54x6 = 17,496 + 2-bit residual 65,536x2 = 131,072 -> 148,568 bit; reads 237,200 (target) / 1,674,000 (source) words per inference",
        "3b": "ws = window + state in RF; wsd = + B 2-bit delay table in RF; RF counts (pre-3e) delay 442/512, LIF 63, MC 125;",
        "3c": "event = neuron receives >=1 arriving spike (all connection weights non-zero); delay arrival t0+1+d_ij; closed-form decay cost not counted; state words per core ceil(u_c*d/2)",
        "3d": "merged packets, all layers: one packet per (sample, step, layer, source core) to each target core of that layer; layer coverage as baseline",
        "3e": "source-side delay, method a (cheaper): 54 target cores incl. self for the delay mechanism (source local connections still delayed); packets stay 53 target cores (self = local, no packet; comm unchanged from 3d). Storage: source window 15,104 bit (one per source core, k_s x 59) + 4-slot residual window 55,296 bit (54 x 4 x 256); 54 full copies (815,616 bit) removed. Reads (words/inference): source D 32,400 + target residual 204,800 = 237,200 delay; source window 23,800 + residual window 102,400 = 126,200 window; every count rounded per (core, time step); delay reads and window reads packed separately; delay reads and entries never share a word. Method b (time queue, 14-bit entry = source neuron 8 + target core 6, 4 entries/word) reported for comparison: queue write+read 111,551.42 words, source D 32,400, residual 204,800, residual window 102,400; queue peak per core (max over samples) = 10,970 entries on the largest core, 187,247 entries total, queue storage 2,623,232 bit (40,988 words) in RF; method b replaces the source window, no source-window reads.",
        "labels": "energy numbers projected; unit prices simulated (CACTI) or characterized (E_AC/E_MAC/E_HOP); spike/event/hop counts measured",
        "limitation": "CACTI 300 K LSTP SRAM access time 1.08366 ns (RF 0.640975 ns) > 0.5 ns at 2 GHz; t_inf keeps F = 2 GHz; access time noted as a limitation",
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
            row = [("baseline", rec["baseline"]),
                   ("3a", rec["a3"]),
                   ("3b ws", rec["b3"]["ws"]), ("3b wsd", rec["b3"]["wsd"]),
                   ("3c ws", rec["c3"]["ws"]), ("3c wsd", rec["c3"]["wsd"]),
                   ("3d ws", rec["d3"]["ws"]), ("3d wsd", rec["d3"]["wsd"]),
                   ("3e-a ws", rec["e3"]["ws"]), ("3e-a wsd", rec["e3"]["wsd"])]
            if "b_wsd" in rec["e3"]:
                row.append(("3e-b wsd", rec["e3"]["b_wsd"]))
            for label, c in row:
                print(f"   {label:8s} total {c['total_uJ']:8.3f}  syn {c['synaptic_uJ']:.3f} neu {c['neuron_uJ']:.3f} "
                      f"st {c['state_uJ']:.3f} dly {c['delay_read_uJ']:.3f} win {c['window_read_uJ']:.3f} "
                      f"wr {c['weight_read_uJ']:.3f} wk {c['weight_leak_uJ']:.6f} leak {c['leak_uJ']:.6f} comm {c['comm_uJ']:.3f}")


if __name__ == "__main__":
    main()
