# Study 3 - summary (main configuration: target-core grouping, wsd)

Final = baseline -> 3a -> 3b (wsd) -> 3c -> 3d -> 3e (method a).
Baseline uses the Step 1 accounting (per-synapse delay table, full window copies, unmerged packets).
Weight leakage is included in both weight cases (it is a separate column in the term table).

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
