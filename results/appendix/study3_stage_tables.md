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
