# Study 3 — Energy of the proposed mechanisms (analysis only)

**[English](README.md) | [中文](README.zh.md)**

Study 3 is an analytical estimate. No RTL is written and no model is trained;
the existing trained checkpoints and their spike traces are used. All numbers
are **per inference**, averaged over the 2,264 SHD test samples (T = 100). The
three models are the **delay model (model B 2-bit, from Study 2B)**, the
**multi-compartment model (MC)** and the **LIF model**, all at T = 100, on the
single-layer 90 % placement (mix90).

The five steps are: Step 1 baseline (Section 3) → Step 2 unit energies
(Section 1) → Step 3 mechanisms 3a–3e (Section 4) → Step 4 report (Section 5).

## 1. Unit energies

CACTI 7.0 ([HewlettPackard/cacti](https://github.com/HewlettPackard/cacti)),
45 nm, low-standby-power cells (itrs-lstp), at **300 K and 360 K**. Scratch-RAM
type (no tag array), 1 read-write port, block size 8 bytes (64-bit word),
associativity 1.

| structure | T | read pJ | write pJ | access ns | leakage per bank | per bit |
|---|---|---|---|---|---|---|
| 8 KB SRAM (64-bit word) | 300 K | 8.40586 | 9.00727 | 1.08366 | 0.000192114 mW | 2.931 pW |
| 8 KB SRAM (64-bit word) | 360 K | 8.40586 | 9.00727 | 1.08366 | 0.00247275 mW | 37.73 pW |
| 256 B RF (scratch RAM, 64-bit word) | 300 K | 1.65919 | 1.82097 | 0.640975 | 6.58888e-6 mW | 3.217 pW |
| 256 B RF (scratch RAM, 64-bit word) | 360 K | 1.65919 | 1.82097 | 0.640975 | 8.48073e-5 mW | 41.4 pW |

- **Label: simulated** (CACTI). The configs and outputs are in `cacti/` (file
  map: `cacti/STUDY3_FILES.md`).
- CACTI has no register-file model; the 256 B register file is modelled as a
  256 B scratch RAM (64-bit word, 1 read-write port).
- Per-bit SRAM leakage used below: 0.000192114 mW / 65,536 bit = 2.931 pW/bit;
  RF leakage 6.58888e-6 mW per 256 B bank.
- Cited unit prices (**characterized**, same values Study 1 cites), with
  sources:
  - E_AC = 0.9 pJ per synaptic op — Horowitz 2014, Fig. 1.1.9 (45 nm, 0.9 V,
    32-bit FP Add)
  - E_MAC = 4.6 pJ per neuron MAC — Horowitz 2014, Fig. 1.1.9 (FP Add 0.9 +
    FP Mult 3.7)
  - E_HOP = 3.5 pJ per hop — Davies et al. 2018 (Loihi), Table 2
- **Sensitivity**: 360 K, the **same itrs-lstp cells** (CACTI): read/write/access
  unchanged (SRAM 8.40586 / 9.00727 pJ, 1.08366 ns; RF 1.65919 / 1.82097 pJ,
  0.640975 ns); leakage 0.00247275 mW per 8 KB bank and 8.48073e-5 mW per 256 B
  bank (37.73 pW/bit SRAM, 41.4 pW/bit RF; 12.87× the 300 K values). Values in
  `results/main/unit_energies.json`; totals in Section 5.
- **Limitation (clock frequency)**: at 300 K LSTP the SRAM access time is
  1.08366 ns (RF 0.640975 ns), longer than the 0.5 ns period at 2 GHz. A
  single-cycle access would cap the clock at ~0.92 GHz (SRAM) / ~1.56 GHz (RF).
  `t_inf` keeps the Study 1 setting F = 2 GHz; a multi-cycle access or a lower
  clock would be needed with LSTP cells.

## 2. Main configuration and appendix

The configurations come from three binary choices: grouping (2) × fast-tier
scope (2) × weight case (2). The **main configuration** is:
**target-core grouping, wsd, both weight cases**. The other configurations are
kept in the appendix.

**Grouping.** A clock-driven core reads its own words every time step, so the
**target-core grouping** is the main result: one group per target core, words
packed across source neurons inside the target core (10 6-bit delays per word,
32 2-bit residuals per word, 64 window bits per word). The `(source neuron,
target core)` grouping — a group is one source neuron × one target core, words
packed only inside the group (`ceil(6k/64)` words for the delay table) — applies
only to reads started by a spike, so it is reported in the appendix.

**Fast-tier scope.** Step 3b moves the spike window and the neuron state to a
register file. Because the window is read every step — and the delay table is
read every step as well — the second variant also moves the delay table (B
2-bit: D + 2-bit residual) into the register file: `wsd`, next to the literal
3b, `ws` (window + state only). **wsd is the main variant; ws is in the
appendix.**

**Weight case.** Both cases are reported: weights resident and weights in the
target-core SRAM with reuse R = 4 (strict per-synapse: each weight `(i,j)` is
read `ceil(u_ij / 4)` times, where `u_ij` is the number of spikes of source
neuron i). The weights are stored in **both** cases and their leakage is a
separate line (`weight_leak_uJ`); the two cases differ only in the weight read.

LIF and MC have no window and no delay table, so both groupings and both
fast-tier scopes coincide for them; only the two weight cases differ. All 12
unique waterfall figures are reported (6 main + 6 appendix).

## 3. Baseline

**Setup.** Clock-driven core. Weights, delays, spike window and neuron state
are in SRAM, packed in 64-bit words: 10 6-bit delays, 32 2-bit residuals,
64 window bits, 2 32-bit states per word. Every time step reads its whole
data set (no event filtering).

**Placements** (8×8 mesh, 64 cores):
- delay model (B 2-bit, mix90): hidden2 = the Study 2B single-layer 90 %
  placement (54 cores, k = 1–16 neurons per core); hidden1 = 256 neurons over
  all 64 cores, 4 per core; output (20) = Study 1 rule, cores 61–63.
- LIF / MC: Study 1 sequential placement over 724 neurons on 64 cores
  (hidden1 cores 0–31, hidden2 cores 31–62, output cores 62–63).

**Model data** (measured from checkpoints / traces):

| model | weights bit | delay bit | spike window | state bit | N | d_state | SOP | t_inf µs | comm µJ |
|---|---|---|---|---|---|---|---|---|---|
| delay (B 2-bit) | 5,554,816 | 393,216 | 54 × 15,104 = 815,616 | 16,384 | 512 | 1 | 3,813,242 | 30.19 | 6.495 |
| LIF | 6,015,616 | 0 | 0 | 22,528 | 704 | 1 | 4,705,348 | 37.31 | 3.679 |
| MC | 6,421,120 | 0 | 0 | 180,224 | 704 | 8 | 5,239,870 | 45.34 | 4.807 |

- weights bit = non-delay parameters × 32 bit (includes biases / BN; the
  weight read counts synaptic weights only, through SOP).
- delay bit at the baseline: the per-synapse 6-bit table (393,216 bit),
  expanded from B 2-bit's D + residual.
- spike window: one copy per hidden2 target core (54 copies).
- SOP, t_inf: t_inf = (SOP + N·T·d_state) / (64 cores × 2 GHz).

**Accounting.**
- synaptic = SOP × E_AC
- neuron = N × T × d_state × E_MAC
- state = Σ_c ceil(k_c·d_state/2) words per step × T × (read + write), rounded
  per core
- spike-window read: target-core grouping Σ_c ceil(256 k_c/64) words/step;
  source grouping 1 word per (source neuron, target core) group = 256·n_used
  words/step; × T × E_READ
- delay read (per-synapse 6-bit table): target-core grouping
  Σ_c ceil(256 k_c/10) = 6,579 words/step; source grouping
  256·Σ_c ceil(6 k_c/64) = 15,360 words/step; × T × E_READ
- weight read (weights in SRAM, reuse R = 4): strict per-synapse; each weight
  `(i,j)` is read `ceil(u_ij/4)` times; weights live in the target core's
  SRAM, so a load is `ceil(k_c/2)` words per (source neuron, target core)
  group. Weights resident: no weight read (weights still stored and leaking).
- leak = all stored bits (state + delay + window copies + weights) × 2.931 pW/bit
  × t_inf; the weight part is reported separately (`weight_leak_uJ`).
- communication: unmerged packets, all layers: a hidden1 spike goes to every
  core holding a hidden2 neuron; a hidden2 spike goes to every core holding a
  hidden2 or output neuron; hops summed over the target cores.
- 64-bit word packing: 10 6-bit values, 32 2-bit residuals, 64 window bits,
  2 32-bit states, 2 32-bit weights per word.

**Baseline energy, main configuration** (µJ per inference; target-core
grouping):

| model | weights | syn | neuron | state | delay | window | wread | leak | leak 360K | weight leak | weight leak 360K | comm | **total** | total 360K |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| delay_model_B2bit | resident | 3.432 | 0.236 | 0.472 | 5.530 | 0.861 | 0.000 | 0.000108 | 0.001396 | 0.000492 | 0.006328 | 6.495 | **17.026** | 17.033 |
| delay_model_B2bit | sram_r4 | 3.432 | 0.236 | 0.472 | 5.530 | 0.861 | 4.483 | 0.000108 | 0.001396 | 0.000492 | 0.006328 | 6.495 | **21.509** | 21.516 |
| LIF | resident | 4.235 | 0.324 | 0.650 | 0.000 | 0.000 | 0.000 | 0.000002 | 0.000032 | 0.000658 | 0.008468 | 3.679 | **8.888** | 8.896 |
| LIF | sram_r4 | 4.235 | 0.324 | 0.650 | 0.000 | 0.000 | 5.542 | 0.000002 | 0.000032 | 0.000658 | 0.008468 | 3.679 | **14.430** | 14.438 |
| MC | resident | 4.716 | 2.591 | 4.904 | 0.000 | 0.000 | 0.000 | 0.000024 | 0.000308 | 0.000853 | 0.010984 | 4.807 | **17.018** | 17.029 |
| MC | sram_r4 | 4.716 | 2.591 | 4.904 | 0.000 | 0.000 | 6.140 | 0.000024 | 0.000308 | 0.000853 | 0.010984 | 4.807 | **23.158** | 23.169 |

## 4. Mechanisms (cumulative, one at a time)

### 3a. Core-pair delays (model B 2-bit, from Study 2B)
- delay storage: 393,216 → **148,568 bit** (D: 54×54×6 = 17,496 for the
  hidden2 cores; residual: 65,536 × 2 = 131,072).
- delay reads: target-core grouping 237,200 words/inference (2,372 per step);
  source grouping 1,674,000 words/inference (16,740 per step); the window
  reads are unchanged.
- changes: delay read and leak (delay bits). In the source grouping the delay
  read rises (15,360 → 16,740 words/step) because D (one word per (source
  core, target core)) and the residual (one word per (source neuron, target
  core) group) both need their own word.

**After 3a, main configuration** (target-core grouping; µJ per inference):

| model | weights | syn | neuron | state | delay | window | wread | leak | leak 360K | weight leak | weight leak 360K | comm | **total** | total 360K |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| delay_model_B2bit | resident | 3.432 | 0.236 | 0.472 | 1.994 | 0.861 | 0.000 | 0.000087 | 0.001117 | 0.000492 | 0.006328 | 6.495 | **13.490** | 13.497 |
| delay_model_B2bit | sram_r4 | 3.432 | 0.236 | 0.472 | 1.994 | 0.861 | 4.483 | 0.000087 | 0.001117 | 0.000492 | 0.006328 | 6.495 | **17.973** | 17.980 |
| LIF | resident | 4.235 | 0.324 | 0.650 | 0.000 | 0.000 | 0.000 | 0.000002 | 0.000032 | 0.000658 | 0.008468 | 3.679 | **8.888** | 8.896 |
| LIF | sram_r4 | 4.235 | 0.324 | 0.650 | 0.000 | 0.000 | 5.542 | 0.000002 | 0.000032 | 0.000658 | 0.008468 | 3.679 | **14.430** | 14.438 |
| MC | resident | 4.716 | 2.591 | 4.904 | 0.000 | 0.000 | 0.000 | 0.000024 | 0.000308 | 0.000853 | 0.010984 | 4.807 | **17.018** | 17.029 |
| MC | sram_r4 | 4.716 | 2.591 | 4.904 | 0.000 | 0.000 | 6.140 | 0.000024 | 0.000308 | 0.000853 | 0.010984 | 4.807 | **23.158** | 23.169 |

### 3b. Fast tier (two scopes)
- `ws`: spike window + neuron state in a register file.
- `wsd`: the same, plus the B 2-bit delay table (D + residual) in the
  register file.
- RF: multiple 256 B banks per core, rounded per core: delay 442 (ws) / 512
  (wsd), LIF 63, MC 125 banks.
- prices: 1.65919 / 1.82097 pJ per 64-bit word read / write; RF leakage
  6.58888e-6 mW per 256 B bank at 300 K LSTP. SRAM leakage is removed for the
  moved data; RF leakage is counted on the whole banks.
- changes: window / state (and delay, for wsd) read at the RF price; leak.

**After 3b, main configuration** (target-core grouping, wsd; µJ per inference):

| model | weights | syn | neuron | state | delay | window | wread | leak | leak 360K | weight leak | weight leak 360K | comm | **total** | total 360K |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| delay_model_B2bit | resident | 3.432 | 0.236 | 0.094 | 0.394 | 0.170 | 0.000 | 0.000102 | 0.001311 | 0.000492 | 0.006328 | 6.495 | **10.821** | 10.828 |
| delay_model_B2bit | sram_r4 | 3.432 | 0.236 | 0.094 | 0.394 | 0.170 | 4.483 | 0.000102 | 0.001311 | 0.000492 | 0.006328 | 6.495 | **15.304** | 15.311 |
| LIF | resident | 4.235 | 0.324 | 0.130 | 0.000 | 0.000 | 0.000 | 0.000015 | 0.000199 | 0.000658 | 0.008468 | 3.679 | **8.368** | 8.376 |
| LIF | sram_r4 | 4.235 | 0.324 | 0.130 | 0.000 | 0.000 | 5.542 | 0.000015 | 0.000199 | 0.000658 | 0.008468 | 3.679 | **13.910** | 13.918 |
| MC | resident | 4.716 | 2.591 | 0.980 | 0.000 | 0.000 | 0.000 | 0.000037 | 0.000481 | 0.000853 | 0.010984 | 4.807 | **13.095** | 13.105 |
| MC | sram_r4 | 4.716 | 2.591 | 0.980 | 0.000 | 0.000 | 6.140 | 0.000037 | 0.000481 | 0.000853 | 0.010984 | 4.807 | **19.235** | 19.246 |

### 3c. Event-triggered updates
- event = a neuron receives at least one arriving spike through a non-zero
  weight (all weights of the three models are non-zero, checked).
- delay model: hidden1 — any input spike at t; hidden2 — any hidden1 spike at
  t (feedforward) or any hidden2 spike arriving at `t0 + 1 + d_ij` (d from
  effective_delays(); row i = target, col j = source).
- LIF / MC: hidden1 — any input spike; hidden2 — any hidden1 spike.
- updates per inference: 38,589 / 53,055 / 53,073 vs 51,200 / 70,400 / 70,400
  clock-driven (24.6 % fewer for all three models). Skipped updates: 12,611 /
  17,345 / 17,327.
- state words per step per core `ceil(u_c·d_state/2)`; per inference 20,786 /
  28,086 / 212,293.
- changes: neuron = updates × d_state × E_MAC; state at the RF price (after
  3b). The closed-form decay for the skipped steps is exact for LIF and MC
  neurons (and for the delay model, whose neurons are LIF); its O(1)-per-gap
  arithmetic is not counted.

**After 3c, main configuration** (target-core grouping, wsd; µJ per inference):

| model | weights | syn | neuron | state | delay | window | wread | leak | leak 360K | weight leak | weight leak 360K | comm | **total** | total 360K |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| delay_model_B2bit | resident | 3.432 | 0.178 | 0.072 | 0.394 | 0.170 | 0.000 | 0.000102 | 0.001311 | 0.000492 | 0.006328 | 6.495 | **10.741** | 10.748 |
| delay_model_B2bit | sram_r4 | 3.432 | 0.178 | 0.072 | 0.394 | 0.170 | 4.483 | 0.000102 | 0.001311 | 0.000492 | 0.006328 | 6.495 | **15.224** | 15.231 |
| LIF | resident | 4.235 | 0.244 | 0.098 | 0.000 | 0.000 | 0.000 | 0.000015 | 0.000199 | 0.000658 | 0.008468 | 3.679 | **8.256** | 8.264 |
| LIF | sram_r4 | 4.235 | 0.244 | 0.098 | 0.000 | 0.000 | 5.542 | 0.000015 | 0.000199 | 0.000658 | 0.008468 | 3.679 | **13.798** | 13.806 |
| MC | resident | 4.716 | 1.953 | 0.739 | 0.000 | 0.000 | 0.000 | 0.000037 | 0.000481 | 0.000853 | 0.010984 | 4.807 | **12.216** | 12.227 |
| MC | sram_r4 | 4.716 | 1.953 | 0.739 | 0.000 | 0.000 | 6.140 | 0.000037 | 0.000481 | 0.000853 | 0.010984 | 4.807 | **18.356** | 18.367 |

### 3d. Merged packets (all layers)
- one packet per (sample, step, layer, source core) to each target core of
  that layer; the layer coverage is the same as the unmerged baseline
  (hidden1 + hidden2).
- communication: delay 6.495 → 4.058; LIF 3.679 → 1.727; MC 4.807 → 1.976 µJ.

**After 3d, main configuration** (target-core grouping, wsd; µJ per inference):

| model | weights | syn | neuron | state | delay | window | wread | leak | leak 360K | weight leak | weight leak 360K | comm | **total** | total 360K |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| delay_model_B2bit | resident | 3.432 | 0.178 | 0.072 | 0.394 | 0.170 | 0.000 | 0.000102 | 0.001311 | 0.000492 | 0.006328 | 4.058 | **8.304** | 8.311 |
| delay_model_B2bit | sram_r4 | 3.432 | 0.178 | 0.072 | 0.394 | 0.170 | 4.483 | 0.000102 | 0.001311 | 0.000492 | 0.006328 | 4.058 | **12.787** | 12.794 |
| LIF | resident | 4.235 | 0.244 | 0.098 | 0.000 | 0.000 | 0.000 | 0.000015 | 0.000199 | 0.000658 | 0.008468 | 1.727 | **6.304** | 6.312 |
| LIF | sram_r4 | 4.235 | 0.244 | 0.098 | 0.000 | 0.000 | 5.542 | 0.000015 | 0.000199 | 0.000658 | 0.008468 | 1.727 | **11.846** | 11.854 |
| MC | resident | 4.716 | 1.953 | 0.739 | 0.000 | 0.000 | 0.000 | 0.000037 | 0.000481 | 0.000853 | 0.010984 | 1.976 | **9.385** | 9.396 |
| MC | sram_r4 | 4.716 | 1.953 | 0.739 | 0.000 | 0.000 | 6.140 | 0.000037 | 0.000481 | 0.000853 | 0.010984 | 1.976 | **15.525** | 15.536 |

### 3e. Source-side delay

With core-pair delays, all targets in core c use the same D[source core, c],
so the source core can keep its own window and send the spike to core c at the
right time (t0 + 1 + D); only the 2-bit residual needs a small 4-slot window at
the target core. The target cores for the delay mechanism are the 54 hidden2
cores (including the source core itself — the local connections still go
through the delay mechanism); the packet count stays 53 target cores (self =
local, no packet).

- **Window storage**: one window at each source core (k_s × 59 bit = 15,104 bit
  in total) + a 4-slot residual window at each target core (4 × 256 bit ×
  54 = 55,296 bit) = **70,400 bit**; the 54 full copies (815,616 bit) are
  removed. Delay table unchanged (148,568 bit).
- **Window and delay reads**: two methods (counts per core × per time step;
  delay reads and window reads packed separately, delay reads and queue entries
  never share a word):
  - **a** (chosen, cheaper): every step the source core reads the D table
    (32,400 words/inference) and the window at offset D (23,800); the target
    core reads the residual table (204,800) and the residual window (102,400).
    Total **363,400 words/inference**.
  - **b** (comparison): a 14-bit entry (source neuron 8 bit + target core
    6 bit), 4 entries/word; on a spike, one entry per target core is written
    into a time queue and read at the send step. Queue write + read
    **111,551.42 words/inference**; total **451,151.42 words/inference**;
    method b replaces the source window.
- **Queue size (method b; queue in RF)**:

| queue item | value |
|---|---|
| entry | 14 bit (source neuron 8 + target core 6), 4 entries per 64-bit word |
| peak pending entries per core (max over samples) | 10,970 entries (largest core), 2,743 words |
| peak pending entries, all cores | 187,247 entries |
| queue storage | 2,623,232 bit (40,988 words), part of the 3e-b RF total (1,426 banks) |
| queue writes / reads | 64,285.24 / 47,266.18 words per inference (total 111,551.42) |

- **Packet count** (hidden2 layer, per inference):

| stage | 3a | 3b | 3c | 3d | 3e |
|---|---|---|---|---|---|
| packets | 248,581.1 | 248,581.1 | 248,581.1 | 145,452.5 | 145,452.5 |

  3e does not change the packet count: it equals 3d's merged count (the
  unmerged count before 3d is 4,690.2 spikes × 53 = 248,581.1; hidden1 is not
  affected). Communication energy stays 3d's merged value.
- **New total and leakage change** (main configuration, wsd): total
  **8.344 / 12.827 µJ** (resident / SRAM R=4); 3e-a is 0.039 µJ above 3d.
  Why: the delay reads are unchanged (237,200 words/inference) and the
  target's residual window replaces its full-window read at the same word
  count (102,400); the only net extra is the source-side window query at
  offset D (23,800 words/inference → +0.039 µJ), while removing the 54 window
  copies saves only 0.00007 µJ of leakage at 300 K LSTP. Leakage
  **0.000593 → 0.000523 µJ** (RF banks 512 → 156). Method b: 8.489 / 12.972 µJ
  (leak 0.000775).

**After 3e, main configuration** (target-core grouping, wsd, method a; µJ per
inference):

| model | weights | syn | neuron | state | delay | window | wread | leak | leak 360K | weight leak | weight leak 360K | comm | **total** | total 360K |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| delay_model_B2bit | resident | 3.432 | 0.178 | 0.072 | 0.394 | 0.209 | 0.000 | 0.000031 | 0.000399 | 0.000492 | 0.006328 | 4.058 | **8.344** | 8.350 |
| delay_model_B2bit | sram_r4 | 3.432 | 0.178 | 0.072 | 0.394 | 0.209 | 4.483 | 0.000031 | 0.000399 | 0.000492 | 0.006328 | 4.058 | **12.827** | 12.833 |
| LIF | resident | 4.235 | 0.244 | 0.098 | 0.000 | 0.000 | 0.000 | 0.000015 | 0.000199 | 0.000658 | 0.008468 | 1.727 | **6.304** | 6.312 |
| LIF | sram_r4 | 4.235 | 0.244 | 0.098 | 0.000 | 0.000 | 5.542 | 0.000015 | 0.000199 | 0.000658 | 0.008468 | 1.727 | **11.846** | 11.854 |
| MC | resident | 4.716 | 1.953 | 0.739 | 0.000 | 0.000 | 0.000 | 0.000037 | 0.000481 | 0.000853 | 0.010984 | 1.976 | **9.385** | 9.396 |
| MC | sram_r4 | 4.716 | 1.953 | 0.739 | 0.000 | 0.000 | 6.140 | 0.000037 | 0.000481 | 0.000853 | 0.010984 | 1.976 | **15.525** | 15.536 |

**After 3e, delay model with method b** (wsd; µJ per inference):

| model | weights | syn | neuron | state | delay | window | wread | leak | leak 360K | weight leak | weight leak 360K | comm | **total** | total 360K |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| delay_model_B2bit | resident | 3.432 | 0.178 | 0.072 | 0.394 | 0.170 | 0.000 | 0.000284 | 0.003651 | 0.000492 | 0.006328 | 4.058 | **8.489** | 8.499 |
| delay_model_B2bit | sram_r4 | 3.432 | 0.178 | 0.072 | 0.394 | 0.170 | 4.483 | 0.000284 | 0.003651 | 0.000492 | 0.006328 | 4.058 | **12.972** | 12.982 |






## 5. Report

**5.1 Summary table (300 K, itrs-lstp)** — target-core grouping, wsd, µJ per
inference, every stage (3e shown for both read methods, a and b):

| model | weights | baseline | 3a | 3b | 3c | 3d | 3e-a | 3e-b | reduction % | reduction × |
|---|---|---|---|---|---|---|---|---|---|---|
| delay (B 2-bit) | resident | 17.026 | 13.490 | 10.821 | 10.741 | 8.304 | 8.344 | 8.489 | 51.00 % | 2.04 |
| delay (B 2-bit) | sram_r4 | 21.509 | 17.973 | 15.304 | 15.224 | 12.787 | 12.827 | 12.972 | 40.37 % | 1.68 |
| LIF | resident | 8.888 | 8.888 | 8.368 | 8.256 | 6.304 | 6.304 | 6.304 | 29.07 % | 1.41 |
| LIF | sram_r4 | 14.430 | 14.430 | 13.910 | 13.798 | 11.846 | 11.846 | 11.846 | 17.91 % | 1.22 |
| MC | resident | 17.018 | 17.018 | 13.095 | 12.216 | 9.385 | 9.385 | 9.385 | 44.85 % | 1.81 |
| MC | sram_r4 | 23.158 | 23.158 | 19.235 | 18.356 | 15.525 | 15.525 | 15.525 | 32.96 % | 1.49 |

(LIF/MC have no delay mechanism: 3e-a = 3e-b = 3d.)

**Reduction vs baseline, each stage (300 K), % / ×**:

| model | weights | 3a | 3b | 3c | 3d | 3e-a | 3e-b |
|---|---|---|---|---|---|---|---|
| delay (B 2-bit) | resident | 20.77 % / 1.26× | 36.44 % / 1.57× | 36.91 % / 1.59× | 51.23 % / 2.05× | 51.00 % / 2.04× | 50.14 % / 2.01× |
| delay (B 2-bit) | sram_r4 | 16.44 % / 1.20× | 28.85 % / 1.41× | 29.22 % / 1.41× | 40.55 % / 1.68× | 40.37 % / 1.68× | 39.69 % / 1.66× |
| LIF | resident | 0.00 % / 1.00× | 5.85 % / 1.06× | 7.11 % / 1.08× | 29.07 % / 1.41× | 29.07 % / 1.41× | 29.07 % / 1.41× |
| LIF | sram_r4 | 0.00 % / 1.00× | 3.60 % / 1.04× | 4.38 % / 1.05× | 17.91 % / 1.22× | 17.91 % / 1.22× | 17.91 % / 1.22× |
| MC | resident | 0.00 % / 1.00× | 23.05 % / 1.30× | 28.22 % / 1.39× | 44.85 % / 1.81× | 44.85 % / 1.81× | 44.85 % / 1.81× |
| MC | sram_r4 | 0.00 % / 1.00× | 16.94 % / 1.20× | 20.74 % / 1.26× | 32.96 % / 1.49× | 32.96 % / 1.49× | 32.96 % / 1.49× |

**5.2 Sensitivity (360 K, itrs-lstp)** — same configuration, same cells, only
the leakage changes:

| model | weights | baseline | 3a | 3b | 3c | 3d | 3e-a | 3e-b | reduction % | reduction × |
|---|---|---|---|---|---|---|---|---|---|---|
| delay (B 2-bit) | resident | 17.033 | 13.497 | 10.828 | 10.748 | 8.311 | 8.350 | 8.499 | 50.98 % | 2.04 |
| delay (B 2-bit) | sram_r4 | 21.516 | 17.980 | 15.311 | 15.231 | 12.794 | 12.833 | 12.982 | 40.36 % | 1.68 |
| LIF | resident | 8.896 | 8.896 | 8.376 | 8.264 | 6.312 | 6.312 | 6.312 | 29.04 % | 1.41 |
| LIF | sram_r4 | 14.438 | 14.438 | 13.918 | 13.806 | 11.854 | 11.854 | 11.854 | 17.90 % | 1.22 |
| MC | resident | 17.029 | 17.029 | 13.105 | 12.227 | 9.396 | 9.396 | 9.396 | 44.83 % | 1.81 |
| MC | sram_r4 | 23.169 | 23.169 | 19.246 | 18.367 | 15.536 | 15.536 | 15.536 | 32.95 % | 1.49 |

**Reduction vs baseline, each stage (360 K), % / ×**:

| model | weights | 3a | 3b | 3c | 3d | 3e-a | 3e-b |
|---|---|---|---|---|---|---|---|
| delay (B 2-bit) | resident | 20.76 % / 1.26× | 36.43 % / 1.57× | 36.90 % / 1.58× | 51.21 % / 2.05× | 50.98 % / 2.04× | 50.11 % / 2.00× |
| delay (B 2-bit) | sram_r4 | 16.44 % / 1.20× | 28.84 % / 1.41× | 29.21 % / 1.41× | 40.54 % / 1.68× | 40.36 % / 1.68× | 39.67 % / 1.66× |
| LIF | resident | 0.00 % / 1.00× | 5.84 % / 1.06× | 7.10 % / 1.08× | 29.04 % / 1.41× | 29.04 % / 1.41× | 29.04 % / 1.41× |
| LIF | sram_r4 | 0.00 % / 1.00× | 3.60 % / 1.04× | 4.37 % / 1.05× | 17.90 % / 1.22× | 17.90 % / 1.22× | 17.90 % / 1.22× |
| MC | resident | 0.00 % / 1.00× | 23.04 % / 1.30× | 28.20 % / 1.39× | 44.83 % / 1.81× | 44.83 % / 1.81× | 44.83 % / 1.81× |
| MC | sram_r4 | 0.00 % / 1.00× | 16.93 % / 1.20× | 20.73 % / 1.26× | 32.95 % / 1.49× | 32.95 % / 1.49× | 32.95 % / 1.49× |

**5.3 Waterfall figures** — `figs/main/` / `figs/appendix/`, 12 figures: 6 main (delay target-core
wsd; LIF/MC target-core ws) + 6 appendix. Each figure shows baseline → after
3a → after 3b → after 3c → after 3d → after 3e (stage totals, with the delta to
the previous stage). File names:
`<model>__<grouping>__3b-<ws|wsd>__weights-<resident|sram_r4>.png`.

**5.4 Energy-term table** — `results/appendix/study3_energy_terms.csv` (long table,
128 rows: model, grouping, 3b scope, weight case, stage, each term, weight leak
separately, total, rf_count, label) and `results/appendix/study3_energy_terms.md`
(readable tables). The main-configuration per-stage tables are also in
`results/main/study3_main_tables.md`; the full tables for every configuration are in
Appendix A.

**5.5 Two weight cases** — weights resident and weights in SRAM with reuse
R = 4, in every table and figure; weights are stored in both cases (weight
leakage is a separate line); the two cases differ only in the weight read.

**5.6 Labels** — every energy number is **projected**; unit prices are
**simulated** (CACTI, 300 K LSTP; 360 K LSTP sensitivity) or **characterized**
(E_AC / E_MAC / E_HOP); SOP, spike, event, hop counts and model sizes are
**measured**; t_inf is **projected**.

## 6. Assumptions and notes

- Step 1 refers to the packed accounting of Study 2B Item 2, which groups by
  `(spike, target core)` (event-triggered). Study 3 reads the window every step,
  so the reads are counted per step in the two groupings of Section 2; the
  64-bit word packing (one access per word read) is the same.
- The delay model's hidden1 placement (64 cores × 4) is chosen for this
  analysis; the hidden2 placement is Study 2B's mix90; the LIF/MC placement is
  Study 1's sequential placement. The output neurons use the Study 1 rule.
- Weights in SRAM live in the target core's SRAM; words are packed only inside
  a (source neuron, target core) group.
- The weight bit count (from the non-delay parameter count) includes biases
  and BN parameters; the weight read counts synaptic weights only.
- Leakage: one SRAM per-bit leakage value (2.931 pW/bit at 300 K LSTP) is
  applied linearly to every stored bit — a projected extrapolation, and the
  weight part is reported separately. RF leakage is counted per whole 256 B
  bank. The 360 K LSTP sensitivity uses 3.773e-11 W/bit (same cells, only the
  leakage scales).
- State words are rounded per core; RF banks are rounded per core.
- Event-triggered updates: weights are tested for being non-zero; all weights
  of the three models are non-zero. The closed-form decay arithmetic is not
  counted.
- The delay model's neurons are LIF (plain LIF, no adaptive threshold), so the
  event-triggered update is exact for it as well.
- After 3a the delay table counts only the 54×54 D entries used by the hidden2
  cores (17,496 bit) + the 2-bit residual (131,072 bit) = 148,568 bit.
- 3e: 54 target cores (including self) for the delay mechanism, 53 for
  packets; method b queue entry = 14 bit, 4 entries/word, queue capacity per
  core = max over samples of the peak pending entries; queue placed in RF;
  method b replaces the source window.
- `t_inf` uses F = 2 GHz (Study 1 setting); the LSTP access time (1.084 ns) is
  a clock-frequency limitation: single-cycle access would cap the clock at
  ~0.92 GHz (SRAM) / ~1.56 GHz (RF) (see Section 1).
- All energies are per inference (mean over the 2,264 test samples).

## 7. Files and reproduction

| file | content |
|---|---|
| `results/main/unit_energies.json` + `cacti/` | Step 2 unit prices: 300 K itrs-lstp, 360 K itrs-lstp sensitivity (hp files kept as reference), configs and outputs |
| `results/study3_baseline.json` | Step 1 baseline, all configurations, weight leak separate |
| `results/study3_spike_counts_*.npz`, `study3_any_spikes_b2_mix90.npz` | per-neuron spike counts (and delays) |
| `results/study3_events.json`, `study3_events_perstep.npz`, `study3_state_words_perstep.npz` | 3c event counts and per-step state words |
| `results/study3_comm_all_layers.json` | 3d unmerged / merged comm (all layers) |
| `results/main/study3_3e_D_mix90.npy`, `study3_3e_queue_peak.npy` | B2 D table (64×64), 3e queue per-core peaks |
| `results/main/study3_3e_reads.json` / `.npz` | 3e per-core per-time-step reads (methods a/b) |
| `results/main/study3_3e_queue.json` | 3e method b queue: per-step writes/reads |
| `results/study3_stages.json` | baseline → 3a → 3b → 3c → 3d → 3e (a) / 3e-b, every configuration, with `_notes` |
| `results/appendix/study3_energy_terms.csv` / `.md` | flat energy-term table |
| `results/appendix/study3_stage_tables.md` | full per-stage tables for every configuration (Appendix A) |
| `results/main/study3_main_tables.md` | main-configuration per-stage tables |
| `results/main/study3_summary.md` / `results/main/study3_sensitivity_360K.json` | summary and sensitivity tables |
| `figs/main/*.png`, `figs/appendix/*.png` | 12 waterfall figures |

Reproduce (using the Python environment of DelRec and `D:\DelRec`):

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

