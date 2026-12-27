# Study 3 — Energy of the proposed mechanisms (analysis only)

Study 3 (advisor email 5, Part 2) is an analytical estimate. No RTL is written
and no model is trained; the existing trained checkpoints and their spike
traces are used. All numbers are **per inference**, averaged over the 2,264
SHD test samples (T = 100). The three models are the **delay model (model B
2-bit, from Study 2B)**, the **multi-compartment model (MC)** and the **LIF
model**, all at T = 100, on the single-layer 90 % placement (mix90).

The five steps are: Step 1 baseline (Section 3) → Step 2 unit energies
(Section 1) → Step 3 mechanisms 3a–3d (Section 4) → Step 4 report (Section 5).

## 1. Unit energies (Step 2)

CACTI 7.0 ([HewlettPackard/cacti](https://github.com/HewlettPackard/cacti)),
45 nm, 360 K. Scratch-RAM type (no tag array), 1 read-write port, block size
8 bytes (64-bit word), associativity 1.

| structure | read pJ | write pJ | access ns | leakage mW |
|---|---|---|---|---|
| 8 KB SRAM (64-bit word) | 7.19637 | 7.39339 | 0.2936 | 11.0621 |
| 256 B RF (scratch RAM, 64-bit word) | 1.39656 | 1.50818 | 0.1668 | 0.383067 |

- **Label: simulated** (CACTI). 360 K is the CACTI sample-config default; at
  300 K the leakage is 4.82461 mW (SRAM) / 0.16707 mW (RF) and the access
  energy is unchanged. 300 K is kept for sensitivity only; the adopted value
  is 360 K.
- CACTI has no register-file model; the 256 B register file is modelled as a
  256 B scratch RAM (64-bit word, 1 read-write port).
- Per-bit SRAM leakage used below: 11.0621 mW / 65,536 bit = 168.8 nW/bit;
  RF leakage 0.383067 mW per 256 B bank.
- Cited unit prices (**characterized**, same values Study 1 cites):
  E_AC = 0.9 pJ per synaptic op, E_MAC = 4.6 pJ per neuron MAC,
  E_HOP = 3.5 pJ per hop.

## 2. Why eight configurations

Three binary choices are reported in full — two groupings × two fast-tier
scopes × two weight cases — and no configuration is designated as the main
one.

**Grouping (2).** The advisor's Item 2 accounting groups each read by
`(spike, target core)`. In Study 3, however, the spike window is read **every
step**: the window shifts in a new bit each step, and the bit that an offset
points at is a new bit every step, so a spike-triggered grouping no longer
describes the window read. We therefore keep the group shape but count per
step, in two groupings. The **source grouping** is `(source neuron, target
core)` — the direct per-step analogue of `(spike, target core)`: a group is
one source neuron × one target core, and words are packed only inside the
group (`ceil(6k/64)` words for the delay table; one word for the k window
queries). The **target-core grouping** is one group per target core: words may
be packed across source neurons inside the target core, so the 64-bit words
are filled better (10 6-bit delays per word, 32 2-bit residuals per word, 64
window bits per word). Together the two groupings bound the same per-step
scan: the source grouping is the conservative one (no cross-source packing),
the target-core grouping is the higher-utilization one.

**Fast-tier scope (2).** Step 3b moves the spike window and the neuron state
to a register file. Because the window is read every step — and the delay
table is read every step as well — a second variant also moves the delay
table (B 2-bit: D + 2-bit residual) into the register file: `wsd`, next to
the literal 3b, `ws` (window + state only).

**Weight case (2).** Weights resident (no weight read energy) and weights in
the target-core SRAM with reuse R = 4 (strict per-synapse: each weight
`(i,j)` is read `ceil(u_ij / 4)` times, where `u_ij` is the number of spikes
of source neuron i).

**Total: 2 × 2 × 2 = 8 configurations for the delay model.** LIF and MC have
no window and no delay table, so both groupings and both fast-tier scopes
coincide for them; only the two weight cases differ (2 each). All 12 unique
waterfall figures are reported with equal status.

## 3. Step 1 — baseline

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
  group. Weights resident: no weight read.
- leak = (state + delay + window copies + weights if in SRAM) × 168.8 nW/bit
  × t_inf
- communication: unmerged packets, all layers: a hidden1 spike goes to every
  core holding a hidden2 neuron; a hidden2 spike goes to every core holding a
  hidden2 or output neuron; hops summed over the target cores.
- 64-bit word packing: 10 6-bit values, 32 2-bit residuals, 64 window bits,
  2 32-bit states, 2 32-bit weights per word.

**Baseline energy** (µJ per inference):

| model | grouping | weights | synaptic | neuron | state | delay | window | weight | leak | comm | **total** |
|---|---|---|---|---|---|---|---|---|---|---|---|
| delay | target | resident | 3.432 | 0.236 | 0.395 | 4.734 | 0.737 | 0.000 | 6.244 | 6.495 | **22.273** |
| delay | target | SRAM R=4 | 3.432 | 0.236 | 0.395 | 4.734 | 0.737 | 3.838 | 34.551 | 6.495 | **54.419** |
| delay | source | resident | 3.432 | 0.236 | 0.395 | 11.054 | 9.948 | 0.000 | 6.244 | 6.495 | **37.804** |
| delay | source | SRAM R=4 | 3.432 | 0.236 | 0.395 | 11.054 | 9.948 | 3.838 | 34.551 | 6.495 | **69.949** |
| LIF | — | resident | 4.235 | 0.324 | 0.544 | 0 | 0 | 0.000 | 0.142 | 3.679 | **8.924** |
| LIF | — | SRAM R=4 | 4.235 | 0.324 | 0.544 | 0 | 0 | 4.744 | 38.027 | 3.679 | **51.553** |
| MC | — | resident | 4.716 | 2.591 | 4.108 | 0 | 0 | 0.000 | 1.379 | 4.807 | **17.602** |
| MC | — | SRAM R=4 | 4.716 | 2.591 | 4.108 | 0 | 0 | 5.257 | 50.517 | 4.807 | **71.996** |

## 4. Step 3 — mechanisms (cumulative, one at a time)

### 3a. Core-pair delays (model B 2-bit, from Study 2B)
- delay storage: 393,216 → 155,648 bit (D: 64×64×6 = 24,576; residual:
  65,536 × 2 = 131,072).
- delay reads: target-core grouping 237,200 words/inference (2,372 per step);
  source grouping 1,674,000 words/inference (16,740 per step); the window
  reads are unchanged.
- changes: delay read and leak (delay bits). In the source grouping the delay
  read rises (15,360 → 16,740 words/step) because D (one word per (source
  core, target core)) and the residual (one word per (source neuron, target
  core) group) both need their own word.


### 3a — full per-term table, every configuration

| model | grouping | weights | 3b | syn | neuron | state | delay | window | wread | leak | comm | **total** |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| delay_model_B2bit | target_group | resident | - | 3.432 | 0.236 | 0.395 | 1.707 | 0.737 | 0.000 | 5.033 | 6.495 | **18.035** |
| delay_model_B2bit | target_group | sram_r4 | - | 3.432 | 0.236 | 0.395 | 1.707 | 0.737 | 3.838 | 33.341 | 6.495 | **50.181** |
| delay_model_B2bit | source_group | resident | - | 3.432 | 0.236 | 0.395 | 12.047 | 9.948 | 0.000 | 5.033 | 6.495 | **37.586** |
| delay_model_B2bit | source_group | sram_r4 | - | 3.432 | 0.236 | 0.395 | 12.047 | 9.948 | 3.838 | 33.341 | 6.495 | **69.732** |
| LIF | target_group | resident | - | 4.235 | 0.324 | 0.544 | 0.000 | 0.000 | 0.000 | 0.142 | 3.679 | **8.924** |
| LIF | target_group | sram_r4 | - | 4.235 | 0.324 | 0.544 | 0.000 | 0.000 | 4.744 | 38.027 | 3.679 | **51.553** |
| MC | target_group | resident | - | 4.716 | 2.591 | 4.108 | 0.000 | 0.000 | 0.000 | 1.379 | 4.807 | **17.602** |
| MC | target_group | sram_r4 | - | 4.716 | 2.591 | 4.108 | 0.000 | 0.000 | 5.257 | 50.517 | 4.807 | **71.996** |

### 3b. Fast tier (two scopes)
- `ws`: spike window + neuron state in a register file.
- `wsd`: the same, plus the B 2-bit delay table (D + residual) in the
  register file.
- RF: multiple 256 B banks per core, rounded per core: delay 442 (ws) / 512
  (wsd), LIF 63, MC 125 banks.
- prices: 1.39656 / 1.50818 pJ per 64-bit word read / write; RF leakage
  0.383067 mW per 256 B bank at 360 K. SRAM leakage is removed for the moved
  data; RF leakage is counted on the whole banks.
- changes: window / state (and delay, for wsd) read at the RF price; leak.


### 3b — full per-term table, every configuration (ws / wsd)

| model | grouping | weights | 3b | syn | neuron | state | delay | window | wread | leak | comm | **total** |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| delay_model_B2bit | target_group | resident | ws | 3.432 | 0.236 | 0.079 | 1.707 | 0.143 | 0.000 | 5.905 | 6.495 | **17.996** |
| delay_model_B2bit | target_group | resident | wsd | 3.432 | 0.236 | 0.079 | 0.331 | 0.143 | 0.000 | 5.921 | 6.495 | **16.637** |
| delay_model_B2bit | target_group | sram_r4 | ws | 3.432 | 0.236 | 0.079 | 1.707 | 0.143 | 3.838 | 34.213 | 6.495 | **50.142** |
| delay_model_B2bit | target_group | sram_r4 | wsd | 3.432 | 0.236 | 0.079 | 0.331 | 0.143 | 3.838 | 34.229 | 6.495 | **48.783** |
| delay_model_B2bit | source_group | resident | ws | 3.432 | 0.236 | 0.079 | 12.047 | 1.931 | 0.000 | 5.905 | 6.495 | **30.124** |
| delay_model_B2bit | source_group | resident | wsd | 3.432 | 0.236 | 0.079 | 2.338 | 1.931 | 0.000 | 5.921 | 6.495 | **20.431** |
| delay_model_B2bit | source_group | sram_r4 | ws | 3.432 | 0.236 | 0.079 | 12.047 | 1.931 | 3.838 | 34.213 | 6.495 | **62.269** |
| delay_model_B2bit | source_group | sram_r4 | wsd | 3.432 | 0.236 | 0.079 | 2.338 | 1.931 | 3.838 | 34.229 | 6.495 | **52.577** |
| LIF | target_group | resident | ws (=wsd) | 4.235 | 0.324 | 0.108 | 0.000 | 0.000 | 0.000 | 0.900 | 3.679 | **9.247** |
| LIF | target_group | sram_r4 | ws (=wsd) | 4.235 | 0.324 | 0.108 | 0.000 | 0.000 | 4.744 | 38.786 | 3.679 | **51.876** |
| MC | target_group | resident | ws (=wsd) | 4.716 | 2.591 | 0.818 | 0.000 | 0.000 | 0.000 | 2.171 | 4.807 | **15.103** |
| MC | target_group | sram_r4 | ws (=wsd) | 4.716 | 2.591 | 0.818 | 0.000 | 0.000 | 5.257 | 51.309 | 4.807 | **69.497** |

### 3c. Event-triggered updates
- event = a neuron receives at least one arriving spike through a non-zero
  weight (all weights of the three models are non-zero, checked).
- delay model: hidden1 — any input spike at t; hidden2 — any hidden1 spike at
  t (feedforward) or any hidden2 spike arriving at `t0 + 1 + d_ij` (d from
  effective_delays(); row i = target, col j = source).
- LIF / MC: hidden1 — any input spike; hidden2 — any hidden1 spike.
- updates per inference: 38,589 / 53,055 / 53,073 vs 51,200 / 70,400 / 70,400
  clock-driven (24.6 % fewer for all three models). Skipped updates: 12,611 / 17,345 / 17,327.
- state words per step per core `ceil(u_c·d_state/2)`; per inference 20,786 /
  28,086 / 212,293.
- changes: neuron = updates × d_state × E_MAC; state at the RF price (after
  3b). The closed-form decay for the skipped steps is exact for LIF and MC
  neurons (and for the delay model, whose neurons are LIF); its O(1)-per-gap
  arithmetic is not counted.


### 3c — full per-term table, every configuration

| model | grouping | weights | 3b | syn | neuron | state | delay | window | wread | leak | comm | **total** |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| delay_model_B2bit | target_group | resident | ws | 3.432 | 0.178 | 0.060 | 1.707 | 0.143 | 0.000 | 5.905 | 6.495 | **17.920** |
| delay_model_B2bit | target_group | resident | wsd | 3.432 | 0.178 | 0.060 | 0.331 | 0.143 | 0.000 | 5.921 | 6.495 | **16.561** |
| delay_model_B2bit | target_group | sram_r4 | ws | 3.432 | 0.178 | 0.060 | 1.707 | 0.143 | 3.838 | 34.213 | 6.495 | **50.066** |
| delay_model_B2bit | target_group | sram_r4 | wsd | 3.432 | 0.178 | 0.060 | 0.331 | 0.143 | 3.838 | 34.229 | 6.495 | **48.706** |
| delay_model_B2bit | source_group | resident | ws | 3.432 | 0.178 | 0.060 | 12.047 | 1.931 | 0.000 | 5.905 | 6.495 | **30.047** |
| delay_model_B2bit | source_group | resident | wsd | 3.432 | 0.178 | 0.060 | 2.338 | 1.931 | 0.000 | 5.921 | 6.495 | **20.355** |
| delay_model_B2bit | source_group | sram_r4 | ws | 3.432 | 0.178 | 0.060 | 12.047 | 1.931 | 3.838 | 34.213 | 6.495 | **62.193** |
| delay_model_B2bit | source_group | sram_r4 | wsd | 3.432 | 0.178 | 0.060 | 2.338 | 1.931 | 3.838 | 34.229 | 6.495 | **52.501** |
| LIF | target_group | resident | ws (=wsd) | 4.235 | 0.244 | 0.082 | 0.000 | 0.000 | 0.000 | 0.900 | 3.679 | **9.140** |
| LIF | target_group | sram_r4 | ws (=wsd) | 4.235 | 0.244 | 0.082 | 0.000 | 0.000 | 4.744 | 38.786 | 3.679 | **51.770** |
| MC | target_group | resident | ws (=wsd) | 4.716 | 1.953 | 0.617 | 0.000 | 0.000 | 0.000 | 2.171 | 4.807 | **14.264** |
| MC | target_group | sram_r4 | ws (=wsd) | 4.716 | 1.953 | 0.617 | 0.000 | 0.000 | 5.257 | 51.309 | 4.807 | **68.658** |

### 3d. Merged packets (all layers)
- one packet per (sample, step, layer, source core) to each target core of
  that layer; the layer coverage is the same as the unmerged baseline
  (hidden1 + hidden2).
- communication: delay 6.495 → 4.058; LIF 3.679 → 1.727; MC 4.807 → 1.976 µJ.


### 3d — full per-term table, every configuration

| model | grouping | weights | 3b | syn | neuron | state | delay | window | wread | leak | comm | **total** |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| delay_model_B2bit | target_group | resident | ws | 3.432 | 0.178 | 0.060 | 1.707 | 0.143 | 0.000 | 5.905 | 4.058 | **15.483** |
| delay_model_B2bit | target_group | resident | wsd | 3.432 | 0.178 | 0.060 | 0.331 | 0.143 | 0.000 | 5.921 | 4.058 | **14.124** |
| delay_model_B2bit | target_group | sram_r4 | ws | 3.432 | 0.178 | 0.060 | 1.707 | 0.143 | 3.838 | 34.213 | 4.058 | **47.629** |
| delay_model_B2bit | target_group | sram_r4 | wsd | 3.432 | 0.178 | 0.060 | 0.331 | 0.143 | 3.838 | 34.229 | 4.058 | **46.269** |
| delay_model_B2bit | source_group | resident | ws | 3.432 | 0.178 | 0.060 | 12.047 | 1.931 | 0.000 | 5.905 | 4.058 | **27.610** |
| delay_model_B2bit | source_group | resident | wsd | 3.432 | 0.178 | 0.060 | 2.338 | 1.931 | 0.000 | 5.921 | 4.058 | **17.918** |
| delay_model_B2bit | source_group | sram_r4 | ws | 3.432 | 0.178 | 0.060 | 12.047 | 1.931 | 3.838 | 34.213 | 4.058 | **59.756** |
| delay_model_B2bit | source_group | sram_r4 | wsd | 3.432 | 0.178 | 0.060 | 2.338 | 1.931 | 3.838 | 34.229 | 4.058 | **50.064** |
| LIF | target_group | resident | ws (=wsd) | 4.235 | 0.244 | 0.082 | 0.000 | 0.000 | 0.000 | 0.900 | 1.727 | **7.188** |
| LIF | target_group | sram_r4 | ws (=wsd) | 4.235 | 0.244 | 0.082 | 0.000 | 0.000 | 4.744 | 38.786 | 1.727 | **49.817** |
| MC | target_group | resident | ws (=wsd) | 4.716 | 1.953 | 0.617 | 0.000 | 0.000 | 0.000 | 2.171 | 1.976 | **11.433** |
| MC | target_group | sram_r4 | ws (=wsd) | 4.716 | 1.953 | 0.617 | 0.000 | 0.000 | 5.257 | 51.309 | 1.976 | **65.827** |

**Cumulative stage totals** (µJ per inference; 3b/3c/3d give ws / wsd; LIF
and MC have no delay table so wsd = ws):

| model | grouping | weights | baseline | 3a | 3b ws / wsd | 3c ws / wsd | 3d ws / wsd |
|---|---|---|---|---|---|---|---|
| delay | target | resident | 22.273 | 18.035 | 17.996 / 16.637 | 17.920 / 16.561 | 15.483 / 14.124 |
| delay | target | SRAM R=4 | 54.419 | 50.181 | 50.142 / 48.783 | 50.066 / 48.706 | 47.629 / 46.269 |
| delay | source | resident | 37.804 | 37.586 | 30.124 / 20.431 | 30.047 / 20.355 | 27.610 / 17.918 |
| delay | source | SRAM R=4 | 69.949 | 69.732 | 62.269 / 52.577 | 62.193 / 52.501 | 59.756 / 50.064 |
| LIF | — | resident | 8.924 | 8.924 | 9.247 | 9.140 | 7.188 |
| LIF | — | SRAM R=4 | 51.553 | 51.553 | 51.876 | 51.770 | 49.817 |
| MC | — | resident | 17.602 | 17.602 | 15.103 | 14.264 | 11.433 |
| MC | — | SRAM R=4 | 71.996 | 71.996 | 69.497 | 68.658 | 65.827 |



## 5. Step 4 — report

**5.1 Waterfall figures** — `figs/`, 12 figures (every configuration,
equal status): delay: 2 groupings × 2 3b scopes × 2 weight cases = 8; LIF
and MC: 2 weight cases each. Each figure shows baseline → after 3a → after
3b → after 3c → after 3d (stage totals, with the delta to the previous
stage). File names: `<model>__<grouping>__3b-<ws|wsd>__weights-<resident|sram_r4>.png`.

**5.2 Energy-term table** — `results/study3_energy_terms.csv` (long table,
96 rows: model, grouping, 3b scope, weight case, stage, each term, total,
rf_count, label) and `results/study3_energy_terms.md` (readable tables).

**5.3 Two weight cases** — weights resident and weights in SRAM with reuse
R = 4, in every table and figure.

**5.4 Labels** — every energy number is **projected**; unit prices are
**simulated** (CACTI, 360 K) or **characterized** (E_AC / E_MAC / E_HOP);
SOP, spike, event, hop counts and model sizes are **measured**; t_inf is
**projected**.

## 6. Assumptions and notes

- The email's Step 1 says "use the packed accounting from Item 2". Item 2
  groups by `(spike, target core)` (event-triggered); Study 3 counts the
  reads every step in the two groupings of Section 2, because the spike
  window is read every step. The 64-bit word packing (one access per word
  read) is the same.
- The delay model's hidden1 placement (64 cores × 4) is chosen for this
  analysis; the hidden2 placement is Study 2B's mix90; the LIF/MC placement
  is Study 1's sequential placement. The output neurons use the Study 1 rule.
- Weights in SRAM live in the target core's SRAM; words are packed only
  inside a (source neuron, target core) group.
- The weight bit count (from the non-delay parameter count) includes biases
  and BN parameters; the weight read counts synaptic weights only.
- Leakage: one SRAM per-bit leakage value (168.8 nW/bit, derived from the
  8 KB bank at 360 K) is applied linearly to every stored bit — a projected
  extrapolation. RF leakage is counted per whole 256 B bank.
- State words are rounded per core; RF banks are rounded per core.
- Event-triggered updates: weights are tested for being non-zero; all weights
  of the three models are non-zero. The closed-form decay arithmetic is not
  counted.
- The delay model's neurons are LIF (plain LIF, no adaptive threshold), so
  the event-triggered update is exact for it as well.
- All energies are per inference (mean over the 2,264 test samples).

## 7. Files and reproduction

| file | content |
|---|---|
| `results/unit_energies.json` + `cacti/` | Step 2 unit prices, CACTI configs and outputs |
| `results/study3_baseline.json` | Step 1 baseline, all 8 configurations, with `_notes` |
| `results/study3_spike_counts_*.npz`, `study3_any_spikes_b2_mix90.npz` | per-neuron spike counts (and delays) |
| `results/study3_events.json`, `study3_events_perstep.npz`, `study3_state_words_perstep.npz` | 3c event counts and per-step state words |
| `results/study3_comm_all_layers.json` | 3d unmerged / merged comm (all layers) |
| `results/study3_stages.json` | baseline → 3a → 3b → 3c → 3d, every configuration, with `_notes` |
| `results/study3_energy_terms.csv` / `.md` | energy-term table |
| `figs/*.png` | 12 waterfall figures |

Reproduce (using the Python environment of DelRec and `D:\DelRec`):

```
python study3_spike_counts.py  --delrec D:/DelRec
python study3_forward_any.py  --delrec D:/DelRec
python study3_events.py
python study3_comm_all_layers.py --delrec D:/DelRec
python study3_baseline.py
python study3_stages.py
python study3_terms_table.py
python study3_plot.py
```
