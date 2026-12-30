# Study 3 - summary (main configuration: target-core grouping, wsd)

Final = baseline -> 3a -> 3b (wsd) -> 3c -> 3d -> 3e (method a).
Baseline uses the Step 1 accounting (per-synapse delay table, full window copies, unmerged packets).
Weight leakage is included in both weight cases (it is a separate column in the term table).
Limitation (clock frequency): LSTP SRAM access time 1.08366 ns > 0.5 ns at 2 GHz (single-cycle max clock ~0.92 GHz, RF ~1.56 GHz); t_inf keeps F = 2 GHz.

## Main: 300 K, itrs-lstp (CACTI, simulated)

| model | weights | baseline uJ | final uJ | reduction % | reduction x |
|---|---|---|---|---|---|
| delay (B 2-bit) | resident | 17.026 | 8.344 | 51.00 % | 2.04 |
| delay (B 2-bit) | sram_r4 | 21.509 | 12.827 | 40.37 % | 1.68 |
| LIF | resident | 8.888 | 6.304 | 29.07 % | 1.41 |
| LIF | sram_r4 | 14.430 | 11.846 | 17.91 % | 1.22 |
| MC | resident | 17.018 | 9.385 | 44.85 % | 1.81 |
| MC | sram_r4 | 23.158 | 15.525 | 32.96 % | 1.49 |

## Sensitivity: 360 K, itrs-hp (CACTI, simulated)

| model | weights | baseline uJ | final uJ | reduction % | reduction x |
|---|---|---|---|---|---|
| delay (B 2-bit) | resident | 50.582 | 38.348 | 24.19 % | 1.32 |
| delay (B 2-bit) | sram_r4 | 54.420 | 42.186 | 22.48 % | 1.29 |
| LIF | resident | 46.810 | 45.074 | 3.71 % | 1.04 |
| LIF | sram_r4 | 51.555 | 49.819 | 3.37 % | 1.03 |
| MC | resident | 66.741 | 60.572 | 9.24 % | 1.10 |
| MC | sram_r4 | 71.998 | 65.829 | 8.57 % | 1.09 |

## Queue size (3e, method b; queue in RF)

| item | value |
|---|---|
| entry | 14 bit (source neuron 8 + target core 6), 4 entries per 64-bit word |
| peak pending entries per core (max over samples) | 10970 entries, 2743 words |
| peak pending entries, all cores | 187247 entries |
| queue storage | 2623232 bit (40988 words), part of the 3e-b RF total (1,426 banks) |
| queue writes / reads | 64,285.24 / 47,266.18 words per inference (total 111,551.42) |

## Packet count (hidden2 layer, per inference)

| stage | 3a | 3b | 3c | 3d | 3e |
|---|---|---|---|---|---|
| packets | 248,581.1 | 248,581.1 | 248,581.1 | 145,452.5 | 145,452.5 |
