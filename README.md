# Study 3 — Energy of the proposed mechanisms (analysis only)

Study 3 (advisor email 5, Part 2; updated by email 6) is an analytical estimate.
No RTL is written and no model is trained; the existing trained checkpoints and
their spike traces are used. All numbers are **per inference**, averaged over the
2,264 SHD test samples (T = 100). Models: the **delay model (model B 2-bit, Study
2B)**, the **multi-compartment model (MC)** and the **LIF model**, at T = 100,
on the single-layer 90 % placement (mix90).

## 1. Unit energies (Step 2)

CACTI 7.0 ([HewlettPackard/cacti](https://github.com/HewlettPackard/cacti)),
45 nm, **300 K with low-standby-power cells (itrs-lstp) as the main value**
(advisor email 6, Item 2). Scratch-RAM type (no tag array), 1 read-write port,
block size 8 bytes (64-bit word), associativity 1.

| structure | read pJ | write pJ | access ns | leakage per bank | per bit |
|---|---|---|---|---|---|
| 8 KB SRAM (64-bit word) | 8.40586 | 9.00727 | 1.08366 | 0.000192114 mW | 2.931 pW |
| 256 B RF (scratch RAM, 64-bit) | 1.65919 | 1.82097 | 0.640975 | 6.58888e-6 mW | 3.217 pW |

- **Label: simulated** (CACTI). Source: the CACTI configs and outputs are in
  `cacti/` (file map: `cacti/STUDY3_FILES.md`).
- CACTI has no register-file model; the 256 B RF is modelled as a 256 B
  scratch RAM (64-bit word, 1 read-write port).
- Cited unit prices (**characterized**, same as Study 1), with sources:
  - E_AC = 0.9 pJ per synaptic op — Horowitz 2014, Fig. 1.1.9 (45 nm, 0.9 V,
    32-bit FP Add)
  - E_MAC = 4.6 pJ per neuron MAC — Horowitz 2014, Fig. 1.1.9 (FP Add 0.9 +
    FP Mult 3.7)
  - E_HOP = 3.5 pJ per hop — Davies et al. 2018 (Loihi), Table 2
- **Sensitivity**: 360 K, itrs-hp cells (CACTI): SRAM read 7.19637 / write
  7.39339 pJ, leakage 11.0621 mW per 8 KB bank; RF read 1.39656 / write
  1.50818 pJ, leakage 0.383067 mW per 256 B bank. These values are in
  `results/unit_energies.json` and are used for the sensitivity table (§5.6).
- **Limitation (clock frequency)**: at 300 K LSTP the SRAM access time is
  1.08366 ns (RF 0.640975 ns), longer than the 0.5 ns period at 2 GHz. A
  single-cycle access would cap the clock at **~0.92 GHz** (1/1.08366 ns) for
  the SRAM (~1.56 GHz for the RF). `t_inf` keeps the Study 1 setting F = 2 GHz;
  with LSTP cells a multi-cycle access or a lower clock would be needed.

## 2. Main configuration and appendix

Per advisor email 6: **main result = target-core grouping × wsd × both weight
cases**. All other configurations are kept in the appendix.

- **Grouping**: a clock-driven core reads its own words every time step, so the
  **target-core grouping** is the main result; the `(source neuron, target
  core)` grouping applies only to reads started by a spike → appendix.
- **Fast tier**: **wsd** (spike window + neuron state + B 2-bit delay table in
  the RF) is the main 3b variant; `ws` (window + state only) → appendix.
- **Weight cases**: both reported in every table — weights resident and
  weights in SRAM with reuse R = 4. The weights are stored in **both** cases
  and their leakage is a separate line (`weight_leak_uJ`); the two cases differ
  only in the weight read.
- LIF and MC have no spike window and no delay table; the two groupings and the
  two 3b variants coincide for them (only the two weight cases differ).

## 3. Step 1 — baseline

Clock-driven core; weights, delays, spike window and neuron state in SRAM,
packed in 64-bit words (10 6-bit delays, 32 2-bit residuals, 64 window bits,
2 32-bit states per word). The delay table is the per-synapse 6-bit table.

Placements (8×8 mesh, 64 cores): delay model — hidden2 = mix90 (54 cores),
hidden1 = 64 cores × 4, output = cores 61–63; LIF/MC — Study 1 sequential
placement (724 neurons over 64 cores).

Model data: delay model weights 5,554,816 bit, delay table 393,216 bit,
window 54 × 15,104 = 815,616 bit, state 16,384 bit, N = 512, d_state = 1;
LIF weights 6,015,616 bit, state 22,528 bit, N = 704, d_state = 1;
MC weights 6,421,120 bit, state 180,224 bit, N = 704, d_state = 8.
SOP: 3,813,242 (delay), 4,705,348 (LIF), 5,239,870 (MC).
`t_inf` = (SOP + N·T·d_state) / (64 cores × 2 GHz) = 30.19 / 37.31 / 45.34 µs.

**Main configuration (target-core grouping)** (µJ per inference):

| model | weights | syn | neuron | state | delay | window | wread | leak | weight leak | comm | **total** |
|---|---|---|---|---|---|---|---|---|---|---|---|
| delay_model_B2bit | resident | 3.432 | 0.236 | 0.472 | 5.530 | 0.861 | 0.000 | 0.000 | 0.000492 | 6.495 | **17.026** |
| delay_model_B2bit | sram_r4 | 3.432 | 0.236 | 0.472 | 5.530 | 0.861 | 4.483 | 0.000 | 0.000492 | 6.495 | **21.509** |
| LIF | resident | 4.235 | 0.324 | 0.650 | 0.000 | 0.000 | 0.000 | 0.000 | 0.000658 | 3.679 | **8.888** |
| LIF | sram_r4 | 4.235 | 0.324 | 0.650 | 0.000 | 0.000 | 5.542 | 0.000 | 0.000658 | 3.679 | **14.430** |
| MC | resident | 4.716 | 2.591 | 4.904 | 0.000 | 0.000 | 0.000 | 0.000 | 0.000853 | 4.807 | **17.018** |
| MC | sram_r4 | 4.716 | 2.591 | 4.904 | 0.000 | 0.000 | 6.140 | 0.000 | 0.000853 | 4.807 | **23.158** |

Accounting: synaptic = SOP × E_AC; neuron = N·T·d_state × E_MAC; state =
Σ_c ceil(k_c·d_state/2) words/step × T × (read+write); delay read = per-synapse
6-bit table packed 10 values/word (target 6,579 / source 15,360 words/step);
window read = target Σ_c ceil(256·k_c/64) = 1,024 words/step (source: 1 word per
(source neuron, target core) group = 13,824 words/step); weight read = strict
per-synapse `ceil(u_ij/4)` times, target-core SRAM, packB `ceil(k_c/2)` words
per load; leak = all stored bits × 2.931e-12 W/bit × t_inf; comm = unmerged
packets, all layers.

## 4. Step 3 — mechanisms (cumulative, one at a time)

**3a — core-pair delays (model B 2-bit, Study 2B).** Delay table 393,216 →
148,568 bit (D: 54×54×6 = 17,496 for the hidden2 cores; 2-bit residual:
65,536 × 2 = 131,072). Delay reads: target 237,200 / source 1,674,000
words/inference.

**3b — fast tier (ws / wsd).** Window + state to RF (ws); also the B 2-bit
delay table (wsd). RF banks per core: delay model 442 (ws) / 512 (wsd); LIF
63; MC 125. Reads at the RF price; SRAM leakage removed for moved data, RF
leakage counted per whole 256 B bank.

**3c — event-triggered updates.** An event is a neuron receiving ≥1 arriving
spike through a non-zero weight (all weights are non-zero); delay arrival =
t0 + 1 + d_ij. Clock-driven updates 51,200 / 70,400 / 70,400 per inference;
event-triggered 38,589 / 53,055 / 53,073 (skipped 12,611 / 17,345 / 17,327,
24.6 % fewer). State words per step per core ceil(u_c·d_state/2). The
closed-form decay for skipped steps is exact for LIF and MC; its O(1) arithmetic
is not counted.

**3d — merged packets (all layers).** One packet per (sample, step, layer,
source core) to each target core of that layer; the layer coverage is the same
as the unmerged baseline. Communication: delay 6.495 → 4.058, LIF 3.679 →
1.727, MC 4.807 → 1.976 µJ.

**3e — source-side delay (new, after 3d).** With core-pair delays, all targets
in core c use the same D[source core, c], so the source core keeps its own
window and sends the spike to core c at the right time; only the 2-bit residual
needs a small 4-slot window at the target core.

- Storage: source window 15,104 bit (one per source core, k_s × 59) + 4-slot
  residual window 55,296 bit (54 × 4 × 256) = 70,400 bit; the 54 full copies
  (815,616 bit) are removed.
- Target cores for the delay mechanism: 54 (including the source core itself —
  the local hidden2→hidden2 connections still go through the delay mechanism);
  packets stay 53 target cores (self = local, no packet).
- Two read methods (all counts per core × per time step, delay reads and window
  reads packed separately, delay reads and queue entries never share a word):
  - **a** (chosen, cheaper): every step the source core reads the D table
    (32,400 words/inference) and the window at offset D (23,800); the target
    core reads the 2-bit residual table (204,800) and the 4-slot residual
    window (102,400). Total 363,400 words/inference.
  - **b** (comparison): a 14-bit entry (source neuron 8 bit + target core
    6 bit), 4 entries/word; when a neuron spikes, one entry per target core
    into a time queue, read at the send step. Total 451,151.42 words/inference;
    method b replaces the source window.

**Queue size (method b)** — queue placed in RF:

| queue item | value |
|---|---|
| entry width | 14 bit (source neuron 8 + target core 6), 4 entries per 64-bit word |
| peak pending entries per core (max over samples) | 10,970 (largest core), 2,743 words |
| peak pending entries, all cores | 187,247 |
| queue storage | 2,623,232 bit (40,988 words), 1,426 RF banks |
| queue writes / reads | 64,285.24 / 47,266.18 words per inference (total 111,551.42) |

**Packet count (hidden2 layer, per inference)**:

| stage | 3a | 3b | 3c | 3d | 3e |
|---|---|---|---|---|---|
| packets | 248,581 | 248,581 | 248,581 | 145,452.5 | 145,452.5 |

3e does not change the packet count: it equals 3d's merged count (the unmerged
count before 3d is 4,690.2 spikes × 53 = 248,581; hidden1 is not affected).
Communication energy stays 3d's merged value.

- New total (main, wsd): **8.344 / 12.827 µJ** (resident / SRAM R=4); 3e-a is
  0.039 µJ above 3d (window read +23,800 words); leak **0.000593 → 0.000523**
  (RF banks 512 → 156); 3e-b: 8.489 / 12.972 µJ (leak 0.000775).

## 5. Step 4 — report

### 5.1 Summary table (Item 4)

Main configuration (target-core grouping, wsd, 3e-a) with the new leakage
values; final = baseline → 3a → 3b → 3c → 3d → 3e.

| model | weights | baseline µJ | final µJ | reduction % | reduction × |
|---|---|---|---|---|---|
| delay (B 2-bit) | resident | 17.026 | 8.344 | 51.00 % | 2.04 |
| delay (B 2-bit) | sram_r4 | 21.509 | 12.827 | 40.37 % | 1.68 |
| LIF | resident | 8.888 | 6.304 | 29.07 % | 1.41 |
| LIF | sram_r4 | 14.430 | 11.846 | 17.91 % | 1.22 |
| MC | resident | 17.018 | 9.385 | 44.85 % | 1.81 |
| MC | sram_r4 | 23.158 | 15.525 | 32.96 % | 1.49 |

### 5.2 Waterfall figures

`figs/` — 12 figures, one per configuration (baseline → 3a → 3b → 3c → 3d →
3e). **Main** (6): `delay_model_B2bit__target_group__3b-wsd__weights-{resident,sram_r4}.png`,
`LIF__target_group__3b-ws__weights-{resident,sram_r4}.png`,
`MC__target_group__3b-ws__weights-{resident,sram_r4}.png`. Appendix (6): the
source-grouping and ws delay-model figures.

### 5.3 Energy-term table

`results/study3_energy_terms.csv` / `.md` (128 rows): model, grouping, 3b
variant, weights, stage (baseline, 3a, 3b, 3c, 3d, 3e, 3e-b), every energy
term, weight leak separately, total, rf_count, label. The main-configuration
per-stage tables are in `results/study3_main_tables.md`; the full per-stage
tables for every configuration are in Appendix A.

### 5.4 Two weight cases

Weights resident and weights in SRAM with reuse R = 4, in every table and
figure; weights are stored in both cases (weight leak is a separate line); the
two cases differ only in the weight read.

### 5.5 Labels

Every number is labelled: energy numbers = **projected** (measured counts ×
unit prices); unit prices = **simulated** (CACTI, 300 K LSTP main; 360 K hp
sensitivity) or **characterized** (E_AC/E_MAC/E_HOP); SOP, spike, event, hop
counts and model sizes = **measured**; t_inf = **projected**.

### 5.6 Sensitivity: 360 K, itrs-hp

Same main configuration; unit prices from CACTI at 360 K hp.

| model | weights | baseline µJ | final µJ | reduction % | reduction × |
|---|---|---|---|---|---|
| delay (B 2-bit) | resident | 50.582 | 38.348 | 24.19 % | 1.32 |
| delay (B 2-bit) | sram_r4 | 54.420 | 42.186 | 22.48 % | 1.29 |
| LIF | resident | 46.810 | 45.074 | 3.71 % | 1.04 |
| LIF | sram_r4 | 51.555 | 49.819 | 3.37 % | 1.03 |
| MC | resident | 66.741 | 60.572 | 9.24 % | 1.10 |
| MC | sram_r4 | 71.998 | 65.829 | 8.57 % | 1.09 |

(At 360 K hp the weight leakage dominates both totals, so the reductions are
smaller; the 300 K LSTP main values show the mechanism savings.)

## 6. Assumptions and notes

- The email's Step 1 says "use the packed accounting from Item 2" (Item 2
  grouped by (spike, target core)). Study 3 reads the window every step and
  uses the two groupings of §2; the 64-bit word packing (one access per word
  read) is the same.
- Placements: delay hidden2 = Study 2B mix90, hidden1 = 64 cores × 4, output
  = Study 1 rule (cores 61–63); LIF/MC = Study 1 sequential.
- Weights in SRAM live in the target core's SRAM; words packed only inside a
  (source neuron, target core) group (packB). The weight bit count includes
  biases/BN parameters; the weight read counts synaptic weights only, via SOP.
- Leakage: one SRAM per-bit value (2.931 pW/bit at 300 K LSTP) is applied
  linearly to every stored bit — projected extrapolation; RF leakage is counted
  per whole 256 B bank. Sensitivity: 360 K hp per-bit SRAM leakage 1.688e-7 W.
- State words and RF banks are rounded per core.
- Event-triggered updates: weights tested for non-zero; all weights of the
  three models are non-zero; closed-form decay arithmetic not counted; the
  delay model's neurons are LIF so the update is exact for it too.
- D table after 3a counts only the 54×54 entries used by the hidden2 cores
  (17,496 bit) + the 2-bit residual (131,072 bit) = 148,568 bit.
- 3e: 54 target cores (incl. self) for the delay mechanism, 53 for packets;
  method b queue entry = 14 bit, 4 entries/word, queue capacity per core =
  max over samples of the peak pending entries; queue placed in RF; method b
  replaces the source window.
- t_inf uses F = 2 GHz (Study 1 setting); the LSTP access time (1.084 ns) is a
  clock-frequency limitation: single-cycle access would cap the clock at
  ~0.92 GHz (SRAM) / ~1.56 GHz (RF) (see §1).
- All energies are per inference (mean over the 2,264 test samples).

## 7. Files and reproduction

| file | content |
|---|---|
| `results/unit_energies.json` + `cacti/` | Step 2 unit prices: main 300 K itrs-lstp, sensitivity 360 K hp (and 300 K hp), configs and outputs |
| `results/study3_baseline.json` | Step 1 baseline, 8 configurations, weight leak separate |
| `results/study3_spike_counts_*.npz`, `study3_any_spikes_b2_mix90.npz` | per-neuron spike counts, h2 spike trains, delays |
| `results/study3_events.json`, `study3_events_perstep.npz`, `study3_state_words_perstep.npz` | 3c event counts, per-step updated neurons and state words |
| `results/study3_comm_all_layers.json` | unmerged / merged comm, all layers |
| `results/study3_3e_D_mix90.npy`, `study3_3e_queue_peak.npy` | B2 D table (64×64) and 3e queue per-core peaks |
| `results/study3_3e_reads.json` / `.npz` | 3e per-core per-time-step reads (methods a/b) |
| `results/study3_3e_queue.json` | 3e method b queue: per-step edges (write/read words) |
| `results/study3_stages.json` | baseline → 3a → 3b → 3c → 3d → 3e (a) / 3e-b, every configuration |
| `results/study3_energy_terms.csv` / `.md` | flat energy-term table (all configs and stages, weight leak separate) |
| `results/study3_stage_tables.md` | full per-stage tables for every configuration (Appendix A) |
| `results/study3_main_tables.md` | main-configuration per-stage tables |
| `results/study3_summary.md` / `study3_sensitivity_360K.json` | summary table and 360 K sensitivity table |
| `figs/*.png` | 12 waterfall figures (6 main + 6 appendix) |

Reproduce (DelRec Python env, `D:\DelRec`):

```
python study3_spike_counts.py  --delrec D:/DelRec
python study3_forward_any.py  --delrec D:/DelRec
python study3_events.py
python study3_comm_all_layers.py --delrec D:/DelRec
python study3_baseline.py
python study3_3e_D.py --delrec D:/DelRec
python study3_3e_queue.py
python study3_3e_reads.py
python study3_stages.py
python study3_terms_table.py
python study3_stage_tables.py
python study3_main_tables.py
python study3_summary.py
python study3_plot.py
```

## Appendix A — full per-stage tables (all configurations)

## 3a

| model | grouping | weights | 3b | syn | neuron | state | delay | window | wread | leak | weight leak | comm | **total** |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| delay_model_B2bit | target_group | resident | - | 3.432 | 0.236 | 0.472 | 1.994 | 0.861 | 0.000 | 0.000 | 0.000492 | 6.495 | **13.490** |
| delay_model_B2bit | target_group | sram_r4 | - | 3.432 | 0.236 | 0.472 | 1.994 | 0.861 | 4.483 | 0.000 | 0.000492 | 6.495 | **17.973** |
| delay_model_B2bit | source_group | resident | - | 3.432 | 0.236 | 0.472 | 14.071 | 11.620 | 0.000 | 0.000 | 0.000492 | 6.495 | **36.327** |
| delay_model_B2bit | source_group | sram_r4 | - | 3.432 | 0.236 | 0.472 | 14.071 | 11.620 | 4.483 | 0.000 | 0.000492 | 6.495 | **40.810** |
| LIF | target_group | resident | - | 4.235 | 0.324 | 0.650 | 0.000 | 0.000 | 0.000 | 0.000 | 0.000658 | 3.679 | **8.888** |
| LIF | target_group | sram_r4 | - | 4.235 | 0.324 | 0.650 | 0.000 | 0.000 | 5.542 | 0.000 | 0.000658 | 3.679 | **14.430** |
| MC | target_group | resident | - | 4.716 | 2.591 | 4.904 | 0.000 | 0.000 | 0.000 | 0.000 | 0.000853 | 4.807 | **17.018** |
| MC | target_group | sram_r4 | - | 4.716 | 2.591 | 4.904 | 0.000 | 0.000 | 6.140 | 0.000 | 0.000853 | 4.807 | **23.158** |

## 3b

| model | grouping | weights | 3b | syn | neuron | state | delay | window | wread | leak | weight leak | comm | **total** |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| delay_model_B2bit | target_group | resident | ws | 3.432 | 0.236 | 0.094 | 1.994 | 0.170 | 0.000 | 0.000 | 0.000492 | 6.495 | **12.421** |
| delay_model_B2bit | target_group | resident | wsd | 3.432 | 0.236 | 0.094 | 0.394 | 0.170 | 0.000 | 0.000 | 0.000492 | 6.495 | **10.821** |
| delay_model_B2bit | target_group | sram_r4 | ws | 3.432 | 0.236 | 0.094 | 1.994 | 0.170 | 4.483 | 0.000 | 0.000492 | 6.495 | **16.904** |
| delay_model_B2bit | target_group | sram_r4 | wsd | 3.432 | 0.236 | 0.094 | 0.394 | 0.170 | 4.483 | 0.000 | 0.000492 | 6.495 | **15.304** |
| delay_model_B2bit | source_group | resident | ws | 3.432 | 0.236 | 0.094 | 14.071 | 2.294 | 0.000 | 0.000 | 0.000492 | 6.495 | **26.623** |
| delay_model_B2bit | source_group | resident | wsd | 3.432 | 0.236 | 0.094 | 2.777 | 2.294 | 0.000 | 0.000 | 0.000492 | 6.495 | **15.329** |
| delay_model_B2bit | source_group | sram_r4 | ws | 3.432 | 0.236 | 0.094 | 14.071 | 2.294 | 4.483 | 0.000 | 0.000492 | 6.495 | **31.106** |
| delay_model_B2bit | source_group | sram_r4 | wsd | 3.432 | 0.236 | 0.094 | 2.777 | 2.294 | 4.483 | 0.000 | 0.000492 | 6.495 | **19.812** |
| LIF | target_group | resident | ws (=wsd) | 4.235 | 0.324 | 0.130 | 0.000 | 0.000 | 0.000 | 0.000 | 0.000658 | 3.679 | **8.368** |
| LIF | target_group | sram_r4 | ws (=wsd) | 4.235 | 0.324 | 0.130 | 0.000 | 0.000 | 5.542 | 0.000 | 0.000658 | 3.679 | **13.910** |
| MC | target_group | resident | ws (=wsd) | 4.716 | 2.591 | 0.980 | 0.000 | 0.000 | 0.000 | 0.000 | 0.000853 | 4.807 | **13.095** |
| MC | target_group | sram_r4 | ws (=wsd) | 4.716 | 2.591 | 0.980 | 0.000 | 0.000 | 6.140 | 0.000 | 0.000853 | 4.807 | **19.235** |

## 3c

| model | grouping | weights | 3b | syn | neuron | state | delay | window | wread | leak | weight leak | comm | **total** |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| delay_model_B2bit | target_group | resident | ws | 3.432 | 0.178 | 0.072 | 1.994 | 0.170 | 0.000 | 0.000 | 0.000492 | 6.495 | **12.341** |
| delay_model_B2bit | target_group | resident | wsd | 3.432 | 0.178 | 0.072 | 0.394 | 0.170 | 0.000 | 0.000 | 0.000492 | 6.495 | **10.741** |
| delay_model_B2bit | target_group | sram_r4 | ws | 3.432 | 0.178 | 0.072 | 1.994 | 0.170 | 4.483 | 0.000 | 0.000492 | 6.495 | **16.824** |
| delay_model_B2bit | target_group | sram_r4 | wsd | 3.432 | 0.178 | 0.072 | 0.394 | 0.170 | 4.483 | 0.000 | 0.000492 | 6.495 | **15.224** |
| delay_model_B2bit | source_group | resident | ws | 3.432 | 0.178 | 0.072 | 14.071 | 2.294 | 0.000 | 0.000 | 0.000492 | 6.495 | **26.543** |
| delay_model_B2bit | source_group | resident | wsd | 3.432 | 0.178 | 0.072 | 2.777 | 2.294 | 0.000 | 0.000 | 0.000492 | 6.495 | **15.249** |
| delay_model_B2bit | source_group | sram_r4 | ws | 3.432 | 0.178 | 0.072 | 14.071 | 2.294 | 4.483 | 0.000 | 0.000492 | 6.495 | **31.026** |
| delay_model_B2bit | source_group | sram_r4 | wsd | 3.432 | 0.178 | 0.072 | 2.777 | 2.294 | 4.483 | 0.000 | 0.000492 | 6.495 | **19.732** |
| LIF | target_group | resident | ws (=wsd) | 4.235 | 0.244 | 0.098 | 0.000 | 0.000 | 0.000 | 0.000 | 0.000658 | 3.679 | **8.256** |
| LIF | target_group | sram_r4 | ws (=wsd) | 4.235 | 0.244 | 0.098 | 0.000 | 0.000 | 5.542 | 0.000 | 0.000658 | 3.679 | **13.798** |
| MC | target_group | resident | ws (=wsd) | 4.716 | 1.953 | 0.739 | 0.000 | 0.000 | 0.000 | 0.000 | 0.000853 | 4.807 | **12.216** |
| MC | target_group | sram_r4 | ws (=wsd) | 4.716 | 1.953 | 0.739 | 0.000 | 0.000 | 6.140 | 0.000 | 0.000853 | 4.807 | **18.356** |

## 3d

| model | grouping | weights | 3b | syn | neuron | state | delay | window | wread | leak | weight leak | comm | **total** |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| delay_model_B2bit | target_group | resident | ws | 3.432 | 0.178 | 0.072 | 1.994 | 0.170 | 0.000 | 0.000 | 0.000492 | 4.058 | **9.904** |
| delay_model_B2bit | target_group | resident | wsd | 3.432 | 0.178 | 0.072 | 0.394 | 0.170 | 0.000 | 0.000 | 0.000492 | 4.058 | **8.304** |
| delay_model_B2bit | target_group | sram_r4 | ws | 3.432 | 0.178 | 0.072 | 1.994 | 0.170 | 4.483 | 0.000 | 0.000492 | 4.058 | **14.387** |
| delay_model_B2bit | target_group | sram_r4 | wsd | 3.432 | 0.178 | 0.072 | 0.394 | 0.170 | 4.483 | 0.000 | 0.000492 | 4.058 | **12.787** |
| delay_model_B2bit | source_group | resident | ws | 3.432 | 0.178 | 0.072 | 14.071 | 2.294 | 0.000 | 0.000 | 0.000492 | 4.058 | **24.106** |
| delay_model_B2bit | source_group | resident | wsd | 3.432 | 0.178 | 0.072 | 2.777 | 2.294 | 0.000 | 0.000 | 0.000492 | 4.058 | **12.812** |
| delay_model_B2bit | source_group | sram_r4 | ws | 3.432 | 0.178 | 0.072 | 14.071 | 2.294 | 4.483 | 0.000 | 0.000492 | 4.058 | **28.589** |
| delay_model_B2bit | source_group | sram_r4 | wsd | 3.432 | 0.178 | 0.072 | 2.777 | 2.294 | 4.483 | 0.000 | 0.000492 | 4.058 | **17.295** |
| LIF | target_group | resident | ws (=wsd) | 4.235 | 0.244 | 0.098 | 0.000 | 0.000 | 0.000 | 0.000 | 0.000658 | 1.727 | **6.304** |
| LIF | target_group | sram_r4 | ws (=wsd) | 4.235 | 0.244 | 0.098 | 0.000 | 0.000 | 5.542 | 0.000 | 0.000658 | 1.727 | **11.846** |
| MC | target_group | resident | ws (=wsd) | 4.716 | 1.953 | 0.739 | 0.000 | 0.000 | 0.000 | 0.000 | 0.000853 | 1.976 | **9.385** |
| MC | target_group | sram_r4 | ws (=wsd) | 4.716 | 1.953 | 0.739 | 0.000 | 0.000 | 6.140 | 0.000 | 0.000853 | 1.976 | **15.525** |

## 3e

| model | grouping | weights | 3b | syn | neuron | state | delay | window | wread | leak | weight leak | comm | **total** |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| delay_model_B2bit | target_group | resident | ws | 3.432 | 0.178 | 0.072 | 1.994 | 0.209 | 0.000 | 0.000 | 0.000492 | 4.058 | **9.944** |
| delay_model_B2bit | target_group | resident | wsd | 3.432 | 0.178 | 0.072 | 0.394 | 0.209 | 0.000 | 0.000 | 0.000492 | 4.058 | **8.344** |
| delay_model_B2bit | target_group | sram_r4 | ws | 3.432 | 0.178 | 0.072 | 1.994 | 0.209 | 4.483 | 0.000 | 0.000492 | 4.058 | **14.427** |
| delay_model_B2bit | target_group | sram_r4 | wsd | 3.432 | 0.178 | 0.072 | 0.394 | 0.209 | 4.483 | 0.000 | 0.000492 | 4.058 | **12.827** |
| delay_model_B2bit | source_group | resident | ws | 3.432 | 0.178 | 0.072 | 1.994 | 0.209 | 0.000 | 0.000 | 0.000492 | 4.058 | **9.944** |
| delay_model_B2bit | source_group | resident | wsd | 3.432 | 0.178 | 0.072 | 0.394 | 0.209 | 0.000 | 0.000 | 0.000492 | 4.058 | **8.344** |
| delay_model_B2bit | source_group | sram_r4 | ws | 3.432 | 0.178 | 0.072 | 1.994 | 0.209 | 4.483 | 0.000 | 0.000492 | 4.058 | **14.427** |
| delay_model_B2bit | source_group | sram_r4 | wsd | 3.432 | 0.178 | 0.072 | 0.394 | 0.209 | 4.483 | 0.000 | 0.000492 | 4.058 | **12.827** |
| LIF | target_group | resident | ws (=wsd) | 4.235 | 0.244 | 0.098 | 0.000 | 0.000 | 0.000 | 0.000 | 0.000658 | 1.727 | **6.304** |
| LIF | target_group | sram_r4 | ws (=wsd) | 4.235 | 0.244 | 0.098 | 0.000 | 0.000 | 5.542 | 0.000 | 0.000658 | 1.727 | **11.846** |
| MC | target_group | resident | ws (=wsd) | 4.716 | 1.953 | 0.739 | 0.000 | 0.000 | 0.000 | 0.000 | 0.000853 | 1.976 | **9.385** |
| MC | target_group | sram_r4 | ws (=wsd) | 4.716 | 1.953 | 0.739 | 0.000 | 0.000 | 6.140 | 0.000 | 0.000853 | 1.976 | **15.525** |

## 3e-b

| model | grouping | weights | 3b | syn | neuron | state | delay | window | wread | leak | weight leak | comm | **total** |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| delay_model_B2bit | target_group | resident | wsd | 3.432 | 0.178 | 0.072 | 0.394 | 0.170 | 0.000 | 0.000 | 0.000492 | 4.058 | **8.489** |
| delay_model_B2bit | target_group | sram_r4 | wsd | 3.432 | 0.178 | 0.072 | 0.394 | 0.170 | 4.483 | 0.000 | 0.000492 | 4.058 | **12.972** |
| delay_model_B2bit | source_group | resident | wsd | 3.432 | 0.178 | 0.072 | 0.394 | 0.170 | 0.000 | 0.000 | 0.000492 | 4.058 | **8.489** |
| delay_model_B2bit | source_group | sram_r4 | wsd | 3.432 | 0.178 | 0.072 | 0.394 | 0.170 | 4.483 | 0.000 | 0.000492 | 4.058 | **12.972** |

