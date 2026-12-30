# Study 3 - summary (target-core grouping, wsd)

Final = baseline -> 3a -> 3b (wsd) -> 3c -> 3d -> 3e (method a). 300 K and 360 K both use the itrs-lstp cells (CACTI, simulated); at 360 K only the leakage changes (read/write/access stay the same).
Each stage cell is: total uJ (reduction vs baseline: % / x).
Weight leakage is included in both weight cases (separate column in the term table).
LIF and MC have no delay mechanism: their 3e-a = 3e-b = 3d.
Limitation (clock frequency): LSTP SRAM access time 1.08366 ns > 0.5 ns at 2 GHz (single-cycle max clock ~0.92 GHz, RF ~1.56 GHz); t_inf keeps F = 2 GHz.

## 300 K, itrs-lstp

| model | weights | baseline | 3a | 3b | 3c | 3d | 3e-a | 3e-b |
|---|---|---|---|---|---|---|---|---|
| delay (B 2-bit) | resident | 17.026 | 13.490 (20.77 % / 1.26×) | 10.821 (36.44 % / 1.57×) | 10.741 (36.91 % / 1.59×) | 8.304 (51.23 % / 2.05×) | 8.344 (51.00 % / 2.04×) | 8.489 (50.14 % / 2.01×) |
| delay (B 2-bit) | sram_r4 | 21.509 | 17.973 (16.44 % / 1.20×) | 15.304 (28.85 % / 1.41×) | 15.224 (29.22 % / 1.41×) | 12.787 (40.55 % / 1.68×) | 12.827 (40.37 % / 1.68×) | 12.972 (39.69 % / 1.66×) |
| LIF | resident | 8.888 | 8.888 (0.00 % / 1.00×) | 8.368 (5.85 % / 1.06×) | 8.256 (7.11 % / 1.08×) | 6.304 (29.07 % / 1.41×) | 6.304 (29.07 % / 1.41×) | 6.304 (29.07 % / 1.41×) |
| LIF | sram_r4 | 14.430 | 14.430 (0.00 % / 1.00×) | 13.910 (3.60 % / 1.04×) | 13.798 (4.38 % / 1.05×) | 11.846 (17.91 % / 1.22×) | 11.846 (17.91 % / 1.22×) | 11.846 (17.91 % / 1.22×) |
| MC | resident | 17.018 | 17.018 (0.00 % / 1.00×) | 13.095 (23.05 % / 1.30×) | 12.216 (28.22 % / 1.39×) | 9.385 (44.85 % / 1.81×) | 9.385 (44.85 % / 1.81×) | 9.385 (44.85 % / 1.81×) |
| MC | sram_r4 | 23.158 | 23.158 (0.00 % / 1.00×) | 19.235 (16.94 % / 1.20×) | 18.356 (20.74 % / 1.26×) | 15.525 (32.96 % / 1.49×) | 15.525 (32.96 % / 1.49×) | 15.525 (32.96 % / 1.49×) |

## 360 K, itrs-lstp

| model | weights | baseline | 3a | 3b | 3c | 3d | 3e-a | 3e-b |
|---|---|---|---|---|---|---|---|---|
| delay (B 2-bit) | resident | 17.033 | 13.497 (20.76 % / 1.26×) | 10.828 (36.43 % / 1.57×) | 10.748 (36.90 % / 1.58×) | 8.311 (51.21 % / 2.05×) | 8.350 (50.98 % / 2.04×) | 8.499 (50.11 % / 2.00×) |
| delay (B 2-bit) | sram_r4 | 21.516 | 17.980 (16.44 % / 1.20×) | 15.311 (28.84 % / 1.41×) | 15.231 (29.21 % / 1.41×) | 12.794 (40.54 % / 1.68×) | 12.833 (40.36 % / 1.68×) | 12.982 (39.67 % / 1.66×) |
| LIF | resident | 8.896 | 8.896 (0.00 % / 1.00×) | 8.376 (5.84 % / 1.06×) | 8.264 (7.10 % / 1.08×) | 6.312 (29.04 % / 1.41×) | 6.312 (29.04 % / 1.41×) | 6.312 (29.04 % / 1.41×) |
| LIF | sram_r4 | 14.438 | 14.438 (0.00 % / 1.00×) | 13.918 (3.60 % / 1.04×) | 13.806 (4.37 % / 1.05×) | 11.854 (17.90 % / 1.22×) | 11.854 (17.90 % / 1.22×) | 11.854 (17.90 % / 1.22×) |
| MC | resident | 17.029 | 17.029 (0.00 % / 1.00×) | 13.105 (23.04 % / 1.30×) | 12.227 (28.20 % / 1.39×) | 9.396 (44.83 % / 1.81×) | 9.396 (44.83 % / 1.81×) | 9.396 (44.83 % / 1.81×) |
| MC | sram_r4 | 23.169 | 23.169 (0.00 % / 1.00×) | 19.246 (16.93 % / 1.20×) | 18.367 (20.73 % / 1.26×) | 15.536 (32.95 % / 1.49×) | 15.536 (32.95 % / 1.49×) | 15.536 (32.95 % / 1.49×) |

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
