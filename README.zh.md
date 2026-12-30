# Study 3 — 提出机制的能量（纯分析）

Study 3（导师 email 5 Part 2；按 email 6 更新）是分析型估算：不写 RTL、不训练模型，
用已有的训练好的 checkpoint 及其 spike trace。所有数字都是**每次推理**，在 2,264 个
SHD 测试样本上平均（T = 100）。模型：**delay model（model B 2-bit，Study 2B）**、
**multi-compartment model（MC）**、**LIF model**，都在 T = 100、单层 90 % placement
（mix90）上。

## 1. 单位能量（Step 2）

CACTI 7.0（[HewlettPackard/cacti](https://github.com/HewlettPackard/cacti)），45 nm，
**300 K + 低待机单元（itrs-lstp）作为主值**（导师 email 6 Item 2）。scratch RAM 类型
（无 tag array）、1 个读写端口、block size 8 字节（64-bit 字）、associativity 1。

| 结构 | 读 pJ | 写 pJ | 访问 ns | 每 bank 漏电 | 每 bit |
|---|---|---|---|---|---|
| 8 KB SRAM（64-bit 字） | 8.40586 | 9.00727 | 1.08366 | 0.000192114 mW | 2.931 pW |
| 256 B RF（scratch RAM，64-bit） | 1.65919 | 1.82097 | 0.640975 | 6.58888e-6 mW | 3.217 pW |

- **标签：simulated**（CACTI）。来源：CACTI 配置与输出在 `cacti/`（文件对照见 `cacti/STUDY3_FILES.md`）。
- CACTI 没有 register-file 模型；256 B RF 用 256 B scratch RAM（64-bit 字、1 个
  读写端口）建模。
- 引文单价（**characterized**，与 Study 1 相同）及其来源：
  - E_AC = 0.9 pJ/突触操作 — Horowitz 2014, Fig. 1.1.9（45 nm、0.9 V、32-bit FP Add）
  - E_MAC = 4.6 pJ/神经元 MAC — Horowitz 2014, Fig. 1.1.9（FP Add 0.9 + FP Mult 3.7）
  - E_HOP = 3.5 pJ/hop — Davies et al. 2018（Loihi）, Table 2
- **Sensitivity**：360 K、itrs-hp（CACTI）：SRAM 读 7.19637 / 写 7.39339 pJ、漏电
  11.0621 mW 每 8 KB bank；RF 读 1.39656 / 写 1.50818 pJ、漏电 0.383067 mW 每 256 B
  bank。数值在 `results/unit_energies.json`，用于 sensitivity 表（§5.6）。
- **Limitation（时钟频率）**：300 K LSTP 下 SRAM 访问时间 1.08366 ns（RF 0.640975 ns），
  大于 2 GHz 的 0.5 ns 周期。若单周期访问，SRAM 的时钟上限约 **0.92 GHz**
  （1/1.08366 ns；RF 约 1.56 GHz）。`t_inf` 仍用 Study 1 的 F = 2 GHz；用 LSTP 单元需要
  多周期访问或降频。

## 2. 主配置与附录

按导师 email 6：**主结果 = target-core grouping × wsd × 两种权重口径**。其他配置放附录。

- **分组**：clock-driven core 每步读自己的字 → **target-core grouping** 是主结果；
  `(source neuron, target core)` 分组只适用于 spike 触发的读 → 附录。
- **fast tier**：**wsd**（spike 窗口 + neuron state + B 2-bit 延迟表在 RF）是 3b 主
  变体；`ws`（只窗口 + state）→ 附录。
- **权重口径**：每张表都报两种——weights resident 和 weights in SRAM（reuse R = 4）。
  权重**两种口径都存储**（漏电单列 `weight_leak_uJ`）；两口径**只差 weight read**。
- LIF 和 MC 没有 spike 窗口也没有延迟表，两种分组和两个 3b 变体对它们相同（只有两种
  权重口径不同）。

## 3. Step 1 — baseline

clock-driven core；权重、延迟、spike 窗口、neuron state 都在 SRAM，按 64-bit 字打包
（每字 10 个 6-bit 延迟、32 个 2-bit 残差、64 个窗口位、2 个 32-bit 状态）。延迟表是
per-synapse 6-bit 表。

Placement（8×8 mesh，64 核）：delay model — hidden2 = mix90（54 核）、hidden1 =
64 核 × 4、输出 = 核 61–63；LIF/MC — Study 1 顺序 placement（724 神经元在 64 核上）。

模型数据：delay model 权重 5,554,816 bit、延迟表 393,216 bit、窗口 54 × 15,104 =
815,616 bit、state 16,384 bit、N = 512、d_state = 1；LIF 权重 6,015,616 bit、
state 22,528 bit、N = 704、d_state = 1；MC 权重 6,421,120 bit、state 180,224 bit、
N = 704、d_state = 8。SOP：3,813,242（delay）、4,705,348（LIF）、5,239,870（MC）。
`t_inf` = (SOP + N·T·d_state) / (64 核 × 2 GHz) = 30.19 / 37.31 / 45.34 µs。

**主配置（target-core grouping）**（µJ/推理）：

| 模型 | 权重 | syn | neuron | state | 延迟 | 窗口 | wread | leak | weight leak | comm | **total** |
|---|---|---|---|---|---|---|---|---|---|---|---|
| delay_model_B2bit | resident | 3.432 | 0.236 | 0.472 | 5.530 | 0.861 | 0.000 | 0.000 | 0.000492 | 6.495 | **17.026** |
| delay_model_B2bit | sram_r4 | 3.432 | 0.236 | 0.472 | 5.530 | 0.861 | 4.483 | 0.000 | 0.000492 | 6.495 | **21.509** |
| LIF | resident | 4.235 | 0.324 | 0.650 | 0.000 | 0.000 | 0.000 | 0.000 | 0.000658 | 3.679 | **8.888** |
| LIF | sram_r4 | 4.235 | 0.324 | 0.650 | 0.000 | 0.000 | 5.542 | 0.000 | 0.000658 | 3.679 | **14.430** |
| MC | resident | 4.716 | 2.591 | 4.904 | 0.000 | 0.000 | 0.000 | 0.000 | 0.000853 | 4.807 | **17.018** |
| MC | sram_r4 | 4.716 | 2.591 | 4.904 | 0.000 | 0.000 | 6.140 | 0.000 | 0.000853 | 4.807 | **23.158** |

记账：synaptic = SOP × E_AC；neuron = N·T·d_state × E_MAC；state =
Σ_c ceil(k_c·d_state/2) 字/步 × T ×（读+写）；延迟读 = per-synapse 6-bit 表，10 值/字
（target 6,579 / source 15,360 字/步）；窗口读 = target Σ_c ceil(256·k_c/64) =
1,024 字/步（source：每 (源神经元, 目标核) 组 1 字 = 13,824 字/步）；权重读 = 严格
per-synapse `ceil(u_ij/4)` 次、目标核 SRAM、packB 每 load `ceil(k_c/2)` 字；leak =
所有存储位 × 2.931e-12 W/bit × t_inf；comm = unmerged 包、全层。

## 4. Step 3 — 机制（累积，一次加一个）

**3a — core-pair delays（model B 2-bit，Study 2B）**。延迟表 393,216 → 148,568 bit
（D：54×54×6 = 17,496，hidden2 核用；2-bit 残差 65,536 × 2 = 131,072）。延迟读：
target 237,200 / source 1,674,000 字/推理。

**3b — fast tier（ws / wsd）**。窗口 + state 进 RF（ws）；再加上 B 2-bit 延迟表（wsd）。
RF 数（预 3e）：delay model 442（ws）/ 512（wsd）；LIF 63；MC 125。读按 RF 单价；
搬走的数据不再计 SRAM 漏电，RF 漏电按整个 256 B bank 计。

**3c — event-triggered updates**。事件 = 神经元收到 ≥1 个经非零权重到达的 spike
（所有连接权重非零）；延迟到达 = t0 + 1 + d_ij。clock-driven 更新 51,200 / 70,400 /
70,400 次/推理；event-triggered 38,589 / 53,055 / 53,073（跳过 12,611 / 17,345 /
17,327，少 24.6 %）。state 字数/步/核 ceil(u_c·d_state/2)。跳过步的闭式衰减对 LIF/MC
精确；其 O(1) 算术不计。

**3d — merged packets（全层）**。每个 (sample, step, layer, 源核) 一包发给该层的每个
目标核；层覆盖与 unmerged baseline 相同。通信：delay 6.495 → 4.058、LIF 3.679 →
1.727、MC 4.807 → 1.976 µJ。

**3e — source-side delay（新增，在 3d 之后）**。core-pair 延迟下，目标核 c 的所有目标
共享同一个 D[源核, c]，所以源核保留自己的窗口、在正确时刻把 spike 发给核 c；目标核
只需要 2-bit 残差的小窗口（4 槽）。

- 存储：源窗口 15,104 bit（每源核一份，k_s × 59）+ 4 槽残差窗口 55,296 bit
  （54 × 4 × 256）= 70,400 bit；去掉 54 份完整副本（815,616 bit）。
- 延迟机制的目标核：54 个（含源核自身——本地 hidden2→hidden2 连接也走延迟机制）；
  发包仍是 53 个目标核（自身 = 本地，不发包）。
- 两种读法（都按核 × 时间步取整；延迟读与窗口读分开打包；延迟读与 queue entry 不能
  共用一个字）：
  - **a**（采纳，更便宜）：每步源核读 D 表（32,400 字/推理）和 offset D 处的窗口
    （23,800）；目标核读 2-bit 残差表（204,800）和 4 槽残差窗口（102,400）。合计
    363,400 字/推理。
  - **b**（对照）：14-bit entry（源神经元 8 bit + 目标核 6 bit），4 条/字；spike 时
    每目标核写 1 条进时间队列，发送步读出。合计 451,151.42 字/推理；方法 b 取代源窗口。

**Queue size（方法 b）** —— queue 放 RF：

| queue 项 | 值 |
|---|---|
| entry 宽度 | 14 bit（源神经元 8 + 目标核 6），4 条/64-bit 字 |
| 每核峰值待发（跨样本最大） | 10,970 条（最大核），2,743 字 |
| 全部核峰值待发合计 | 187,247 条 |
| queue 存储 | 2,623,232 bit（40,988 字），1,426 RF banks |
| queue 写 / 读 | 64,285.24 / 47,266.18 字/推理（合计 111,551.42） |

**Packet count（hidden2 层，每推理）**：

| stage | 3a | 3b | 3c | 3d | 3e |
|---|---|---|---|---|---|
| packets | 248,581 | 248,581 | 248,581 | 145,452.5 | 145,452.5 |

3e 不改变包数：与 3d 的 merged 包数相同（3d 之前的 unmerged 是 4,690.2 spike × 53 =
248,581；hidden1 不受影响）。通信能量保持 3d 的 merged 值。

- 新 total（主配置，wsd）：**8.344 / 12.827 µJ**（resident / SRAM R=4）；3e-a 比 3d
  高 0.039 µJ（窗口读 +23,800 字）；leak **0.000593 → 0.000523**（RF 512 → 156 banks）；
  3e-b：8.489 / 12.972 µJ（leak 0.000775）。

## 5. Step 4 — 报告

### 5.1 汇总表（Item 4）

主配置（target-core grouping + wsd + 3e-a），用新的漏电值；final = baseline → 3a → 3b
→ 3c → 3d → 3e。

| 模型 | 权重 | baseline µJ | final µJ | reduction % | reduction × |
|---|---|---|---|---|---|
| delay（B 2-bit） | resident | 17.026 | 8.344 | 51.00 % | 2.04 |
| delay（B 2-bit） | sram_r4 | 21.509 | 12.827 | 40.37 % | 1.68 |
| LIF | resident | 8.888 | 6.304 | 29.07 % | 1.41 |
| LIF | sram_r4 | 14.430 | 11.846 | 17.91 % | 1.22 |
| MC | resident | 17.018 | 9.385 | 44.85 % | 1.81 |
| MC | sram_r4 | 23.158 | 15.525 | 32.96 % | 1.49 |

### 5.2 Waterfall 图

`figs/` —— 12 张，每个配置一张（baseline → 3a → 3b → 3c → 3d → 3e）。**主**（6 张）：
`delay_model_B2bit__target_group__3b-wsd__weights-{resident,sram_r4}.png`、
`LIF__target_group__3b-ws__weights-{resident,sram_r4}.png`、
`MC__target_group__3b-ws__weights-{resident,sram_r4}.png`。附录（6 张）：source-grouping
和 ws 的 delay-model 图。

### 5.3 每个能量项的表

`results/study3_energy_terms.csv` / `.md`（128 行）：模型、分组、3b 变体、权重、阶段
（baseline、3a、3b、3c、3d、3e、3e-b）、每个能量项、weight leak 单列、total、
rf_count、label。主配置的各阶段表在 `results/study3_main_tables.md`；全部配置的各阶段
表在附录 A。

### 5.4 两种权重口径

weights resident 和 weights in SRAM（reuse R = 4），每张表和每张图里都有；权重两种
口径都存储（漏电单列）；两口径只差 weight read。

### 5.5 标签

每个数都有标签：能量数字 = **projected**（测量计数 × 单价）；单价 = **simulated**
（CACTI，300 K LSTP 主值；360 K hp sensitivity）或 **characterized**
（E_AC/E_MAC/E_HOP）；SOP、spike、事件、hop 计数和模型规模 = **measured**；t_inf =
**projected**。

### 5.6 Sensitivity：360 K、itrs-hp

同一主配置；单价来自 CACTI 360 K hp。

| 模型 | 权重 | baseline µJ | final µJ | reduction % | reduction × |
|---|---|---|---|---|---|
| delay（B 2-bit） | resident | 50.582 | 38.348 | 24.19 % | 1.32 |
| delay（B 2-bit） | sram_r4 | 54.420 | 42.186 | 22.48 % | 1.29 |
| LIF | resident | 46.810 | 45.074 | 3.71 % | 1.04 |
| LIF | sram_r4 | 51.555 | 49.819 | 3.37 % | 1.03 |
| MC | resident | 66.741 | 60.572 | 9.24 % | 1.10 |
| MC | sram_r4 | 71.998 | 65.829 | 8.57 % | 1.09 |

（360 K hp 下权重漏电主导两边，所以降幅更小；300 K LSTP 主值才体现机制收益。）

## 6. 假设与说明

- 邮件 Step 1 说 "use the packed accounting from Item 2"（Item 2 按 (spike, 目标核)
  分组）。Study 3 每步读窗口，用第 2 节的两种分组；64-bit 字打包（每次字读 = 一次
  访问）相同。
- Placement：delay hidden2 = Study 2B mix90、hidden1 = 64 核 × 4、输出 = Study 1 规则
  （核 61–63）；LIF/MC = Study 1 顺序 placement。
- 权重在 SRAM 里放在目标核的 SRAM；字只在 (源神经元, 目标核) 组内拼（packB）。权重
  bit 数含 bias/BN；权重读只按突触权重、通过 SOP 计。
- 漏电：8 KB bank 的 2.931 pW/bit（300 K LSTP）线性乘到每个存储位——projected 外推；
  RF 漏电按整个 256 B bank 计。Sensitivity：360 K hp 每 bit 漏电 1.688e-7 W。
- state 字数、RF banks 按核取整。
- Event-triggered：按权重是否非零判断；三个模型所有权重都非零；闭式衰减的算术不计；
  delay 模型的神经元是 LIF，事件更新对它也精确。
- 3a 之后 D 表只算 hidden2 核用的 54×54（17,496 bit）+ 2-bit 残差（131,072 bit）
  = 148,568 bit。
- 3e：延迟机制 54 个目标核（含自身）、发包 53 个；方法 b 的 queue entry = 14 bit、
  4 条/字、queue 容量按每核跨样本最大峰值；queue 放 RF；方法 b 取代源窗口。
- `t_inf` 用 F = 2 GHz（Study 1 设定）；LSTP 访问时间 1.084 ns 是时钟频率 limitation：
  单周期访问下时钟上限约 0.92 GHz（SRAM）/ 1.56 GHz（RF）（见 §1）。
- 所有能量都是每次推理（2,264 个测试样本的平均）。

## 7. 文件与复现

| 文件 | 内容 |
|---|---|
| `results/unit_energies.json` + `cacti/` | Step 2 单价：300 K itrs-lstp 主值、360 K hp sensitivity（及 300 K hp）、配置与输出 |
| `results/study3_baseline.json` | Step 1 baseline，8 个配置，weight leak 单列 |
| `results/study3_spike_counts_*.npz`、`study3_any_spikes_b2_mix90.npz` | 逐神经元 spike 计数、h2 spike 轨迹、延迟 |
| `results/study3_events.json`、`study3_events_perstep.npz`、`study3_state_words_perstep.npz` | 3c 事件计数、每步更新神经元数与 state 字数 |
| `results/study3_comm_all_layers.json` | unmerged / merged comm（全层） |
| `results/study3_3e_D_mix90.npy`、`study3_3e_queue_peak.npy` | B2 的 D 表（64×64）、3e queue 每核峰值 |
| `results/study3_3e_reads.json` / `.npz` | 3e 逐核逐时间步读（方法 a / b） |
| `results/study3_3e_queue.json` | 3e 方法 b queue：逐时间步写/读字数 |
| `results/study3_stages.json` | baseline → 3a → 3b → 3c → 3d → 3e（a）/ 3e-b，全部配置 |
| `results/study3_energy_terms.csv` / `.md` | 每个能量项的长表（全部配置与阶段，weight leak 单列） |
| `results/study3_stage_tables.md` | 全部配置的各阶段全口径表（附录 A） |
| `results/study3_main_tables.md` | 主配置的各阶段表 |
| `results/study3_summary.md` / `study3_sensitivity_360K.json` | 汇总表与 360 K sensitivity 表 |
| `figs/*.png` | 12 张 waterfall 图（6 主 + 6 附录） |

复现（DelRec 的 Python 环境，`D:\DelRec`）：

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

## 附录 A — 各阶段全口径表（全部配置）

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

