# Study 3 - summary (main configuration: target-core grouping, wsd)

Final = baseline -> 3a -> 3b (wsd) -> 3c -> 3d -> 3e (method a). 300 K and 360 K both use the itrs-lstp cells (CACTI, simulated); at 360 K only the leakage changes (read/write/access stay the same).
Weight leakage is included in both weight cases (separate column in the term table).
LIF and MC have no delay mechanism: their 3e-a = 3e-b = 3d.
Limitation (clock frequency): LSTP SRAM access time 1.08366 ns > 0.5 ns at 2 GHz (single-cycle max clock ~0.92 GHz, RF ~1.56 GHz); t_inf keeps F = 2 GHz.

## Main: 300 K, itrs-lstp

| model | weights | baseline | 3a | 3b | 3c | 3d | 3e-a | 3e-b | reduction % | reduction × | leak 360K | total 360K |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| delay (B 2-bit) | resident | 17.026 | 13.490 | 10.821 | 10.741 | 8.304 | 8.344 | 8.489 | 51.00 % | 2.04 | 0.006727 | 8.350 |
| delay (B 2-bit) | sram_r4 | 21.509 | 17.973 | 15.304 | 15.224 | 12.787 | 12.827 | 12.972 | 40.37 % | 1.68 | 0.006727 | 12.833 |
| LIF | resident | 8.888 | 8.888 | 8.368 | 8.256 | 6.304 | 6.304 | 6.304 | 29.07 % | 1.41 | 0.008668 | 6.312 |
| LIF | sram_r4 | 14.430 | 14.430 | 13.910 | 13.798 | 11.846 | 11.846 | 11.846 | 17.91 % | 1.22 | 0.008668 | 11.854 |
| MC | resident | 17.018 | 17.018 | 13.095 | 12.216 | 9.385 | 9.385 | 9.385 | 44.85 % | 1.81 | 0.011464 | 9.396 |
| MC | sram_r4 | 23.158 | 23.158 | 19.235 | 18.356 | 15.525 | 15.525 | 15.525 | 32.96 % | 1.49 | 0.011464 | 15.536 |

## Sensitivity: 360 K, itrs-lstp

| model | weights | baseline | 3a | 3b | 3c | 3d | 3e-a | 3e-b | reduction % | reduction × |
|---|---|---|---|---|---|---|---|---|---|---|
| delay (B 2-bit) | resident | 17.033 | 13.497 | 10.828 | 10.748 | 8.311 | 8.350 | 8.499 | 50.98 % | 2.04 |
| delay (B 2-bit) | sram_r4 | 21.516 | 17.980 | 15.311 | 15.231 | 12.794 | 12.833 | 12.982 | 40.36 % | 1.68 |
| LIF | resident | 8.896 | 8.896 | 8.376 | 8.264 | 6.312 | 6.312 | 6.312 | 29.04 % | 1.41 |
| LIF | sram_r4 | 14.438 | 14.438 | 13.918 | 13.806 | 11.854 | 11.854 | 11.854 | 17.90 % | 1.22 |
| MC | resident | 17.029 | 17.029 | 13.105 | 12.227 | 9.396 | 9.396 | 9.396 | 44.83 % | 1.81 |
| MC | sram_r4 | 23.169 | 23.169 | 19.246 | 18.367 | 15.536 | 15.536 | 15.536 | 32.95 % | 1.49 |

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
