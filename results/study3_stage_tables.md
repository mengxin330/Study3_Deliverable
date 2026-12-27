## 3a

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

## 3b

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

## 3c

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

## 3d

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
