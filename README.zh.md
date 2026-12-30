# Study 3 — 提出机制的能量（纯分析）

**[English](README.md) | [中文](README.zh.md)**

Study 3 是分析型估算：不写 RTL、不训练模型，用已有的训练好的 checkpoint 及其 spike
trace。所有数字都是**每次推理**，在 2,264 个 SHD 测试样本上平均（T = 100）。模型：
**delay model（model B 2-bit，来自 Study 2B）**、**multi-compartment model（MC）**、
**LIF model**，都在 T = 100、单层 90 % placement（mix90）上。

五个步骤：Step 1 baseline（第 3 节）→ Step 2 单位能量（第 1 节）→ Step 3 机制 3a–3e
（第 4 节）→ Step 4 报告（第 5 节）。

## 1. 单位能量

CACTI 7.0（[HewlettPackard/cacti](https://github.com/HewlettPackard/cacti)），45 nm，
低待机单元（itrs-lstp），**300 K 和 360 K**。scratch RAM 类型（无 tag array）、1 个
读写端口、block size 8 字节（64-bit 字）、associativity 1。

| 结构 | T | 读 pJ | 写 pJ | 访问 ns | 每 bank 漏电 | 每 bit |
|---|---|---|---|---|---|---|
| 8 KB SRAM（64-bit 字） | 300 K | 8.40586 | 9.00727 | 1.08366 | 0.000192114 mW | 2.931 pW |
| 8 KB SRAM（64-bit 字） | 360 K | 8.40586 | 9.00727 | 1.08366 | 0.00247275 mW | 37.73 pW |
| 256 B RF（scratch RAM，64-bit 字） | 300 K | 1.65919 | 1.82097 | 0.640975 | 6.58888e-6 mW | 3.217 pW |
| 256 B RF（scratch RAM，64-bit 字） | 360 K | 1.65919 | 1.82097 | 0.640975 | 8.48073e-5 mW | 41.4 pW |

- **标签：simulated**（CACTI）。配置与输出在 `cacti/`（文件对照见
  `cacti/STUDY3_FILES.md`）。
- CACTI 没有 register-file 模型；256 B 的 register file 用 256 B scratch RAM
  （64-bit 字、1 个读写端口）建模。
- 下文用的 SRAM 每比特漏电：0.000192114 mW / 65,536 bit = 2.931 pW/bit；RF 漏电
  6.58888e-6 mW 每个 256 B bank。
- 引文单价（**characterized**，与 Study 1 引用的值相同）及其来源：
  - E_AC = 0.9 pJ/突触操作 —— Horowitz 2014, Fig. 1.1.9（45 nm、0.9 V、32-bit FP Add）
  - E_MAC = 4.6 pJ/神经元 MAC —— Horowitz 2014, Fig. 1.1.9（FP Add 0.9 + FP Mult 3.7）
  - E_HOP = 3.5 pJ/hop —— Davies et al. 2018（Loihi）, Table 2
- **Sensitivity**：360 K、**同样的 itrs-lstp 单元**（CACTI）：读/写/访问时间不变
  （SRAM 8.40586 / 9.00727 pJ、1.08366 ns；RF 1.65919 / 1.82097 pJ、0.640975 ns）；
  漏电 0.00247275 mW 每 8 KB bank、8.48073e-5 mW 每 256 B bank（SRAM 37.73 pW/bit、
  RF 41.4 pW/bit，是 300 K 值的 12.87 倍）。数值在 `results/main/unit_energies.json`；
  sensitivity 的总量在第 5 节。
- **Limitation（时钟频率）**：300 K LSTP 下 SRAM 访问时间 1.08366 ns（RF 0.640975 ns），
  大于 2 GHz 的 0.5 ns 周期。若单周期访问，时钟上限约 **0.92 GHz**（SRAM）/
  **~1.56 GHz**（RF）。`t_inf` 仍用 Study 1 的 F = 2 GHz；用 LSTP 单元需要多周期访问或
  降频。

## 2. 主配置与附录

配置来自三个二选一：分组（2）× fast-tier 范围（2）× 权重口径（2）。**主配置**是：
**target-core grouping、wsd、两种权重口径**。其他配置放附录。

**分组**：clock-driven core 每步读自己的字 → **target-core grouping** 是主结果：每组 =
一个目标核，字可以在目标核内跨源神经元拼（10 个 6-bit 延迟/字、32 个 2-bit 残差/字、
64 个窗口位/字）。`(源神经元, 目标核)` 分组——一组 = 一个源神经元 × 一个目标核，字只在
组内拼（延迟表 `ceil(6k/64)` 字）——只适用于 spike 触发的读，放附录。

**fast-tier 范围**：3b 把 spike 窗口和 neuron state 搬进 register file。因为窗口每步都
查——延迟表也每步都查——所以第二个变体把延迟表（B 2-bit：D + 2-bit 残差）也搬进 RF：
`wsd`，与 3b 原文的 `ws`（只窗口 + state）并列。**wsd 是主变体；ws 放附录。**

**权重口径**：两种都报——weights resident 和 weights in SRAM（reuse R = 4，严格逐连接：
每个权重 `(i,j)` 读 `ceil(u_ij/4)` 次，`u_ij` = 源神经元 i 的 spike 数）。权重**两种
口径都存储**，漏电单列（`weight_leak_uJ`）；两口径**只差 weight read**。

LIF 和 MC 没有窗口也没有延迟表，两种分组和两个 fast-tier 变体对它们相同；只有两种权重
口径不同。12 张唯一的 waterfall 图都报（6 主 + 6 附录）。

## 3. Baseline

**设定**：clock-driven core。权重、延迟、spike 窗口、neuron state 都在 SRAM，按
64-bit 字打包：10 个 6-bit 延迟、32 个 2-bit 残差、64 个窗口位、2 个 32-bit 状态
每字。每个时间步读它的全部数据（不做事件过滤）。

**Placement**（8×8 mesh，64 核）：
- delay model（B 2-bit，mix90）：hidden2 = Study 2B 的单层 90 % placement（54 核，
  每核 k = 1–16 个神经元）；hidden1 = 256 个神经元铺满全部 64 核，每核 4 个；输出
  （20）按 Study 1 规则在核 61–63。
- LIF / MC：Study 1 的顺序 placement，724 个神经元在 64 核上（hidden1 核 0–31、
  hidden2 核 31–62、输出核 62–63）。

**模型数据**（来自 checkpoint / trace 的测量）：

| 模型 | 权重 bit | 延迟 bit | 窗口 | state bit | N | d_state | SOP | t_inf µs | comm µJ |
|---|---|---|---|---|---|---|---|---|---|
| delay（B 2-bit） | 5,554,816 | 393,216 | 54 × 15,104 = 815,616 | 16,384 | 512 | 1 | 3,813,242 | 30.19 | 6.495 |
| LIF | 6,015,616 | 0 | 0 | 22,528 | 704 | 1 | 4,705,348 | 37.31 | 3.679 |
| MC | 6,421,120 | 0 | 0 | 180,224 | 704 | 8 | 5,239,870 | 45.34 | 4.807 |

- 权重 bit = 非延迟参数 × 32 bit（含 bias / BN；权重读只按突触权重、通过 SOP 计）。
- baseline 的延迟 bit：per-synapse 6-bit 表（393,216 bit），由 B 2-bit 的 D + 残差展开。
- spike 窗口：每个 hidden2 目标核一份副本（54 份）。
- t_inf = (SOP + N·T·d_state) / (64 核 × 2 GHz)。

**记账**：
- synaptic = SOP × E_AC
- neuron = N × T × d_state × E_MAC
- state = Σ_c ceil(k_c·d_state/2) 字/步 × T ×（读 + 写），按核取整
- spike 窗口读：按目标核分组 Σ_c ceil(256 k_c/64) 字/步；按 (源神经元, 目标核) 分组
  每组 1 字 = 256·n_used 字/步；× T × E_READ
- 延迟读（per-synapse 6-bit 表）：按目标核分组 Σ_c ceil(256 k_c/10) = 6,579 字/步；
  按 (源神经元, 目标核) 分组 256·Σ_c ceil(6 k_c/64) = 15,360 字/步；× T × E_READ
- 权重读（weights in SRAM，reuse R = 4）：严格逐连接；每个权重 `(i,j)` 读
  `ceil(u_ij/4)` 次；权重存在目标核的 SRAM 里，所以每次 load 是每个 (源神经元, 目标核)
  组 `ceil(k_c/2)` 字。weights resident：不计权重读（权重仍存储、仍漏电）。
- leak = 所有存储位（state + 延迟 + 窗口副本 + 权重）× 2.931 pW/bit × t_inf；权重部分
  单列（`weight_leak_uJ`）。
- 通信：unmerged 包、全层：hidden1 的 spike 发给每个持有 hidden2 神经元的核；hidden2
  的 spike 发给每个持有 hidden2 或输出神经元的核；hops 按目标核求和。
- 64-bit 字打包：每字 10 个 6-bit 值、32 个 2-bit 残差、64 个窗口位、2 个 32-bit 状态、
  2 个 32-bit 权重。

**Baseline 能量，主配置**（µJ/推理；target-core grouping）：

| 模型 | 权重 | syn | neuron | state | 延迟 | 窗口 | wread | leak | leak 360K | weight leak | weight leak 360K | comm | **total** | total 360K |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| delay_model_B2bit | resident | 3.432 | 0.236 | 0.472 | 5.530 | 0.861 | 0.000 | 0.000108 | 0.001396 | 0.000492 | 0.006328 | 6.495 | **17.026** | 17.033 |
| delay_model_B2bit | sram_r4 | 3.432 | 0.236 | 0.472 | 5.530 | 0.861 | 4.483 | 0.000108 | 0.001396 | 0.000492 | 0.006328 | 6.495 | **21.509** | 21.516 |
| LIF | resident | 4.235 | 0.324 | 0.650 | 0.000 | 0.000 | 0.000 | 0.000002 | 0.000032 | 0.000658 | 0.008468 | 3.679 | **8.888** | 8.896 |
| LIF | sram_r4 | 4.235 | 0.324 | 0.650 | 0.000 | 0.000 | 5.542 | 0.000002 | 0.000032 | 0.000658 | 0.008468 | 3.679 | **14.430** | 14.438 |
| MC | resident | 4.716 | 2.591 | 4.904 | 0.000 | 0.000 | 0.000 | 0.000024 | 0.000308 | 0.000853 | 0.010984 | 4.807 | **17.018** | 17.029 |
| MC | sram_r4 | 4.716 | 2.591 | 4.904 | 0.000 | 0.000 | 6.140 | 0.000024 | 0.000308 | 0.000853 | 0.010984 | 4.807 | **23.158** | 23.169 |

## 4. 机制（累积，一次加一个）

### 3a. Core-pair delays（model B 2-bit，来自 Study 2B）
- 延迟存储：393,216 → **148,568 bit**（D：54×54×6 = 17,496，hidden2 核用；残差：
  65,536 × 2 = 131,072）。
- 延迟读：按目标核分组 237,200 字/推理（每步 2,372）；按 (源神经元, 目标核) 分组
  1,674,000 字/推理（每步 16,740）；窗口读不变。
- 变化：延迟读、leak（延迟位）。在 (源神经元, 目标核) 分组下延迟读升高
  （15,360 → 16,740 字/步），因为 D（每 (源核, 目标核) 1 字）和残差（每 (源神经元,
  目标核) 组 1 字）各自要占字。

**3a 之后，主配置**（target-core grouping；µJ/推理）：

| 模型 | 权重 | syn | neuron | state | 延迟 | 窗口 | wread | leak | leak 360K | weight leak | weight leak 360K | comm | **total** | total 360K |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| delay_model_B2bit | resident | 3.432 | 0.236 | 0.472 | 1.994 | 0.861 | 0.000 | 0.000087 | 0.001117 | 0.000492 | 0.006328 | 6.495 | **13.490** | 13.497 |
| delay_model_B2bit | sram_r4 | 3.432 | 0.236 | 0.472 | 1.994 | 0.861 | 4.483 | 0.000087 | 0.001117 | 0.000492 | 0.006328 | 6.495 | **17.973** | 17.980 |
| LIF | resident | 4.235 | 0.324 | 0.650 | 0.000 | 0.000 | 0.000 | 0.000002 | 0.000032 | 0.000658 | 0.008468 | 3.679 | **8.888** | 8.896 |
| LIF | sram_r4 | 4.235 | 0.324 | 0.650 | 0.000 | 0.000 | 5.542 | 0.000002 | 0.000032 | 0.000658 | 0.008468 | 3.679 | **14.430** | 14.438 |
| MC | resident | 4.716 | 2.591 | 4.904 | 0.000 | 0.000 | 0.000 | 0.000024 | 0.000308 | 0.000853 | 0.010984 | 4.807 | **17.018** | 17.029 |
| MC | sram_r4 | 4.716 | 2.591 | 4.904 | 0.000 | 0.000 | 6.140 | 0.000024 | 0.000308 | 0.000853 | 0.010984 | 4.807 | **23.158** | 23.169 |

### 3b. Fast tier（两个范围）
- `ws`：spike 窗口 + neuron state 进 register file。
- `wsd`：同上，再加上 B 2-bit 延迟表（D + 残差）进 register file。
- RF：每核多个 256 B bank，按核取整：delay 442（ws）/ 512（wsd）、LIF 63、MC 125 个 bank。
- 单价：1.65919 / 1.82097 pJ 每 64-bit 字读/写；RF 漏电 6.58888e-6 mW 每 256 B bank
  （300 K LSTP）。搬走的数据不再计 SRAM 漏电；RF 漏电按整个 bank 计。
- 变化：窗口 / state（以及 wsd 的延迟）按 RF 单价读；leak。

**3b 之后，主配置**（target-core grouping，wsd；µJ/推理）：

| 模型 | 权重 | syn | neuron | state | 延迟 | 窗口 | wread | leak | leak 360K | weight leak | weight leak 360K | comm | **total** | total 360K |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| delay_model_B2bit | resident | 3.432 | 0.236 | 0.094 | 0.394 | 0.170 | 0.000 | 0.000102 | 0.001311 | 0.000492 | 0.006328 | 6.495 | **10.821** | 10.828 |
| delay_model_B2bit | sram_r4 | 3.432 | 0.236 | 0.094 | 0.394 | 0.170 | 4.483 | 0.000102 | 0.001311 | 0.000492 | 0.006328 | 6.495 | **15.304** | 15.311 |
| LIF | resident | 4.235 | 0.324 | 0.130 | 0.000 | 0.000 | 0.000 | 0.000015 | 0.000199 | 0.000658 | 0.008468 | 3.679 | **8.368** | 8.376 |
| LIF | sram_r4 | 4.235 | 0.324 | 0.130 | 0.000 | 0.000 | 5.542 | 0.000015 | 0.000199 | 0.000658 | 0.008468 | 3.679 | **13.910** | 13.918 |
| MC | resident | 4.716 | 2.591 | 0.980 | 0.000 | 0.000 | 0.000 | 0.000037 | 0.000481 | 0.000853 | 0.010984 | 4.807 | **13.095** | 13.105 |
| MC | sram_r4 | 4.716 | 2.591 | 0.980 | 0.000 | 0.000 | 6.140 | 0.000037 | 0.000481 | 0.000853 | 0.010984 | 4.807 | **19.235** | 19.246 |

### 3c. Event-triggered updates
- 事件 = 神经元收到 ≥1 个经非零权重到达的 spike（三个模型的所有连接权重都非零，已检查）。
- delay 模型：hidden1 —— 该步有任何 input spike；hidden2 —— 该步有任何 hidden1 spike
  （前馈）或任一 hidden2 spike 在 `t0 + 1 + d_ij` 到达（d 来自 effective_delays()；
  行 i = 目标，列 j = 源）。
- LIF / MC：hidden1 —— 有任何 input spike；hidden2 —— 有任何 hidden1 spike。
- 每推理更新次数：38,589 / 53,055 / 53,073，而 clock-driven 是 51,200 / 70,400 /
  70,400（三个模型都少 24.6 %）。跳过的更新数：12,611 / 17,345 / 17,327。
- state 字数/步/核 `ceil(u_c·d_state/2)`；每推理 20,786 / 28,086 / 212,293 字。
- 变化：neuron = 更新次数 × d_state × E_MAC；state 按 RF 单价（在 3b 之后）。跳过步的
  闭式衰减对 LIF 和 MC 神经元精确（delay 模型的神经元也是 LIF，同样精确）；它的
  O(1)/gap 算术不计。

**3c 之后，主配置**（target-core grouping，wsd；µJ/推理）：

| 模型 | 权重 | syn | neuron | state | 延迟 | 窗口 | wread | leak | leak 360K | weight leak | weight leak 360K | comm | **total** | total 360K |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| delay_model_B2bit | resident | 3.432 | 0.178 | 0.072 | 0.394 | 0.170 | 0.000 | 0.000102 | 0.001311 | 0.000492 | 0.006328 | 6.495 | **10.741** | 10.748 |
| delay_model_B2bit | sram_r4 | 3.432 | 0.178 | 0.072 | 0.394 | 0.170 | 4.483 | 0.000102 | 0.001311 | 0.000492 | 0.006328 | 6.495 | **15.224** | 15.231 |
| LIF | resident | 4.235 | 0.244 | 0.098 | 0.000 | 0.000 | 0.000 | 0.000015 | 0.000199 | 0.000658 | 0.008468 | 3.679 | **8.256** | 8.264 |
| LIF | sram_r4 | 4.235 | 0.244 | 0.098 | 0.000 | 0.000 | 5.542 | 0.000015 | 0.000199 | 0.000658 | 0.008468 | 3.679 | **13.798** | 13.806 |
| MC | resident | 4.716 | 1.953 | 0.739 | 0.000 | 0.000 | 0.000 | 0.000037 | 0.000481 | 0.000853 | 0.010984 | 4.807 | **12.216** | 12.227 |
| MC | sram_r4 | 4.716 | 1.953 | 0.739 | 0.000 | 0.000 | 6.140 | 0.000037 | 0.000481 | 0.000853 | 0.010984 | 4.807 | **18.356** | 18.367 |

### 3d. Merged packets（全层）
- 每个 (sample, step, layer, 源核) 一个包，发给该层的每个目标核；层覆盖与 unmerged
  baseline 相同（hidden1 + hidden2）。
- 通信：delay 6.495 → 4.058；LIF 3.679 → 1.727；MC 4.807 → 1.976 µJ。

**3d 之后，主配置**（target-core grouping，wsd；µJ/推理）：

| 模型 | 权重 | syn | neuron | state | 延迟 | 窗口 | wread | leak | leak 360K | weight leak | weight leak 360K | comm | **total** | total 360K |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| delay_model_B2bit | resident | 3.432 | 0.178 | 0.072 | 0.394 | 0.170 | 0.000 | 0.000102 | 0.001311 | 0.000492 | 0.006328 | 4.058 | **8.304** | 8.311 |
| delay_model_B2bit | sram_r4 | 3.432 | 0.178 | 0.072 | 0.394 | 0.170 | 4.483 | 0.000102 | 0.001311 | 0.000492 | 0.006328 | 4.058 | **12.787** | 12.794 |
| LIF | resident | 4.235 | 0.244 | 0.098 | 0.000 | 0.000 | 0.000 | 0.000015 | 0.000199 | 0.000658 | 0.008468 | 1.727 | **6.304** | 6.312 |
| LIF | sram_r4 | 4.235 | 0.244 | 0.098 | 0.000 | 0.000 | 5.542 | 0.000015 | 0.000199 | 0.000658 | 0.008468 | 1.727 | **11.846** | 11.854 |
| MC | resident | 4.716 | 1.953 | 0.739 | 0.000 | 0.000 | 0.000 | 0.000037 | 0.000481 | 0.000853 | 0.010984 | 1.976 | **9.385** | 9.396 |
| MC | sram_r4 | 4.716 | 1.953 | 0.739 | 0.000 | 0.000 | 6.140 | 0.000037 | 0.000481 | 0.000853 | 0.010984 | 1.976 | **15.525** | 15.536 |

### 3e. Source-side delay

core-pair 延迟下，目标核 c 的所有目标共享同一个 D[源核, c]，所以源核保留自己的窗口、
在正确时刻（t0 + 1 + D）把 spike 发给核 c；目标核只需要 2-bit 残差的小窗口（4 槽）。
延迟机制的目标核是 54 个 hidden2 核（含源核自身——本地连接也走延迟机制）；发包仍是 53
个目标核（自身 = 本地，不发包）。

- **窗口存储**：每个源核一份窗口（k_s × 59 bit，合计 15,104 bit）+ 每个目标核一个 4 槽
  残差窗口（4 × 256 bit × 54 = 55,296 bit）= **70,400 bit**；去掉 54 份完整副本
  （815,616 bit）。延迟表不变（148,568 bit）。
- **窗口与延迟读**：两种方法（按核 × 时间步取整；延迟读与窗口读分开打包，延迟读与
  queue entry 不能共用一个字）：
  - **a**（采纳，更便宜）：每步源核读 D 表（32,400 字/推理）和 offset D 处的窗口
    （23,800）；目标核读残差表（204,800）和残差窗口（102,400）。合计
    **363,400 字/推理**。
  - **b**（对照）：14-bit entry（源神经元 8 bit + 目标核 6 bit），4 条/字；spike 时
    每目标核写 1 条进时间队列，发送步读出。queue 写+读 **111,551.42 字/推理**；
    合计 **451,151.42 字/推理**；方法 b 取代源窗口。
- **Queue size（方法 b；queue 放 RF）**：

| queue 项 | 值 |
|---|---|
| entry | 14 bit（源神经元 8 + 目标核 6），4 条/64-bit 字 |
| 每核峰值待发（跨样本最大） | 10,970 条（最大核），2,743 字 |
| 全部核峰值待发合计 | 187,247 条 |
| queue 存储 | 2,623,232 bit（40,988 字），属 3e-b 的 RF 总量（1,426 banks） |
| queue 写 / 读 | 64,285.24 / 47,266.18 字/推理（合计 111,551.42） |

- **Packet count**（hidden2 层，每推理）：

| stage | 3a | 3b | 3c | 3d | 3e |
|---|---|---|---|---|---|
| packets | 248,581.1 | 248,581.1 | 248,581.1 | 145,452.5 | 145,452.5 |

  3e 不改变包数：与 3d 的 merged 包数相同（3d 之前的 unmerged 是 4,690.2 spike × 53 =
  248,581.1；hidden1 不受影响）。通信能量保持 3d 的 merged 值。
- **新 total 与 leak 变化**（主配置，wsd）：total **8.344 / 12.827 µJ**
  （resident / SRAM R=4）；3e-a 比 3d 高 0.039 µJ。原因：延迟读不变（237,200 字/推理），
  目标核的残差窗口与原完整窗口读字数相同（102,400）；净增只有源核在 offset D 处查窗口
  的 23,800 字/推理（+0.039 µJ），而删掉 54 份窗口副本在 300 K LSTP 下只省 0.00007 µJ
  漏电。leak **0.000593 → 0.000523 µJ**（RF 512 → 156 banks）。方法 b：
  8.489 / 12.972 µJ（leak 0.000775）。

**3e 之后，主配置**（target-core grouping，wsd，方法 a；µJ/推理）：

| 模型 | 权重 | syn | neuron | state | 延迟 | 窗口 | wread | leak | leak 360K | weight leak | weight leak 360K | comm | **total** | total 360K |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| delay_model_B2bit | resident | 3.432 | 0.178 | 0.072 | 0.394 | 0.209 | 0.000 | 0.000031 | 0.000399 | 0.000492 | 0.006328 | 4.058 | **8.344** | 8.350 |
| delay_model_B2bit | sram_r4 | 3.432 | 0.178 | 0.072 | 0.394 | 0.209 | 4.483 | 0.000031 | 0.000399 | 0.000492 | 0.006328 | 4.058 | **12.827** | 12.833 |
| LIF | resident | 4.235 | 0.244 | 0.098 | 0.000 | 0.000 | 0.000 | 0.000015 | 0.000199 | 0.000658 | 0.008468 | 1.727 | **6.304** | 6.312 |
| LIF | sram_r4 | 4.235 | 0.244 | 0.098 | 0.000 | 0.000 | 5.542 | 0.000015 | 0.000199 | 0.000658 | 0.008468 | 1.727 | **11.846** | 11.854 |
| MC | resident | 4.716 | 1.953 | 0.739 | 0.000 | 0.000 | 0.000 | 0.000037 | 0.000481 | 0.000853 | 0.010984 | 1.976 | **9.385** | 9.396 |
| MC | sram_r4 | 4.716 | 1.953 | 0.739 | 0.000 | 0.000 | 6.140 | 0.000037 | 0.000481 | 0.000853 | 0.010984 | 1.976 | **15.525** | 15.536 |

**3e 之后，delay model 方法 b**（wsd；µJ/推理）：

| 模型 | 权重 | syn | neuron | state | 延迟 | 窗口 | wread | leak | leak 360K | weight leak | weight leak 360K | comm | **total** | total 360K |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| delay_model_B2bit | resident | 3.432 | 0.178 | 0.072 | 0.394 | 0.170 | 0.000 | 0.000284 | 0.003651 | 0.000492 | 0.006328 | 4.058 | **8.489** | 8.499 |
| delay_model_B2bit | sram_r4 | 3.432 | 0.178 | 0.072 | 0.394 | 0.170 | 4.483 | 0.000284 | 0.003651 | 0.000492 | 0.006328 | 4.058 | **12.972** | 12.982 |






## 5. 报告

**5.1 汇总表（300 K，itrs-lstp）** —— target-core grouping、wsd，µJ/推理，每个阶段
（3e 把两种读法 a、b 都列）：

| 模型 | 权重 | baseline | 3a | 3b | 3c | 3d | 3e-a | 3e-b | reduction % | reduction × |
|---|---|---|---|---|---|---|---|---|---|---|
| delay（B 2-bit） | resident | 17.026 | 13.490 | 10.821 | 10.741 | 8.304 | 8.344 | 8.489 | 51.00 % | 2.04 |
| delay（B 2-bit） | sram_r4 | 21.509 | 17.973 | 15.304 | 15.224 | 12.787 | 12.827 | 12.972 | 40.37 % | 1.68 |
| LIF | resident | 8.888 | 8.888 | 8.368 | 8.256 | 6.304 | 6.304 | 6.304 | 29.07 % | 1.41 |
| LIF | sram_r4 | 14.430 | 14.430 | 13.910 | 13.798 | 11.846 | 11.846 | 11.846 | 17.91 % | 1.22 |
| MC | resident | 17.018 | 17.018 | 13.095 | 12.216 | 9.385 | 9.385 | 9.385 | 44.85 % | 1.81 |
| MC | sram_r4 | 23.158 | 23.158 | 19.235 | 18.356 | 15.525 | 15.525 | 15.525 | 32.96 % | 1.49 |

（LIF/MC 没有延迟机制：3e-a = 3e-b = 3d。）

**各阶段相对 baseline 的 reduction，% / ×（300 K）**：

| 模型 | 权重 | 3a | 3b | 3c | 3d | 3e-a | 3e-b |
|---|---|---|---|---|---|---|---|
| delay（B 2-bit） | resident | 20.77 % / 1.26× | 36.44 % / 1.57× | 36.91 % / 1.59× | 51.23 % / 2.05× | 51.00 % / 2.04× | 50.14 % / 2.01× |
| delay（B 2-bit） | sram_r4 | 16.44 % / 1.20× | 28.85 % / 1.41× | 29.22 % / 1.41× | 40.55 % / 1.68× | 40.37 % / 1.68× | 39.69 % / 1.66× |
| LIF | resident | 0.00 % / 1.00× | 5.85 % / 1.06× | 7.11 % / 1.08× | 29.07 % / 1.41× | 29.07 % / 1.41× | 29.07 % / 1.41× |
| LIF | sram_r4 | 0.00 % / 1.00× | 3.60 % / 1.04× | 4.38 % / 1.05× | 17.91 % / 1.22× | 17.91 % / 1.22× | 17.91 % / 1.22× |
| MC | resident | 0.00 % / 1.00× | 23.05 % / 1.30× | 28.22 % / 1.39× | 44.85 % / 1.81× | 44.85 % / 1.81× | 44.85 % / 1.81× |
| MC | sram_r4 | 0.00 % / 1.00× | 16.94 % / 1.20× | 20.74 % / 1.26× | 32.96 % / 1.49× | 32.96 % / 1.49× | 32.96 % / 1.49× |

**5.2 Sensitivity（360 K，itrs-lstp）** —— 同一配置、同样单元，只有漏电变：

| 模型 | 权重 | baseline | 3a | 3b | 3c | 3d | 3e-a | 3e-b | reduction % | reduction × |
|---|---|---|---|---|---|---|---|---|---|---|
| delay（B 2-bit） | resident | 17.033 | 13.497 | 10.828 | 10.748 | 8.311 | 8.350 | 8.499 | 50.98 % | 2.04 |
| delay（B 2-bit） | sram_r4 | 21.516 | 17.980 | 15.311 | 15.231 | 12.794 | 12.833 | 12.982 | 40.36 % | 1.68 |
| LIF | resident | 8.896 | 8.896 | 8.376 | 8.264 | 6.312 | 6.312 | 6.312 | 29.04 % | 1.41 |
| LIF | sram_r4 | 14.438 | 14.438 | 13.918 | 13.806 | 11.854 | 11.854 | 11.854 | 17.90 % | 1.22 |
| MC | resident | 17.029 | 17.029 | 13.105 | 12.227 | 9.396 | 9.396 | 9.396 | 44.83 % | 1.81 |
| MC | sram_r4 | 23.169 | 23.169 | 19.246 | 18.367 | 15.536 | 15.536 | 15.536 | 32.95 % | 1.49 |

**各阶段相对 baseline 的 reduction，% / ×（360 K）**：

| 模型 | 权重 | 3a | 3b | 3c | 3d | 3e-a | 3e-b |
|---|---|---|---|---|---|---|---|
| delay（B 2-bit） | resident | 20.76 % / 1.26× | 36.43 % / 1.57× | 36.90 % / 1.58× | 51.21 % / 2.05× | 50.98 % / 2.04× | 50.11 % / 2.00× |
| delay（B 2-bit） | sram_r4 | 16.44 % / 1.20× | 28.84 % / 1.41× | 29.21 % / 1.41× | 40.54 % / 1.68× | 40.36 % / 1.68× | 39.67 % / 1.66× |
| LIF | resident | 0.00 % / 1.00× | 5.84 % / 1.06× | 7.10 % / 1.08× | 29.04 % / 1.41× | 29.04 % / 1.41× | 29.04 % / 1.41× |
| LIF | sram_r4 | 0.00 % / 1.00× | 3.60 % / 1.04× | 4.37 % / 1.05× | 17.90 % / 1.22× | 17.90 % / 1.22× | 17.90 % / 1.22× |
| MC | resident | 0.00 % / 1.00× | 23.04 % / 1.30× | 28.20 % / 1.39× | 44.83 % / 1.81× | 44.83 % / 1.81× | 44.83 % / 1.81× |
| MC | sram_r4 | 0.00 % / 1.00× | 16.93 % / 1.20× | 20.73 % / 1.26× | 32.95 % / 1.49× | 32.95 % / 1.49× | 32.95 % / 1.49× |

**5.3 Waterfall 图** —— `figs/main/` / `figs/appendix/`，12 张：6 张主（delay target-core wsd；LIF/MC
target-core ws）+ 6 张附录。每张图是 baseline → after 3a → after 3b → after 3c →
after 3d → after 3e（阶段总能量，带与上一阶段的差）。文件名：
`<model>__<grouping>__3b-<ws|wsd>__weights-<resident|sram_r4>.png`。

**5.4 能量项表** —— `results/appendix/study3_energy_terms.csv`（长表，128 行：模型、分组、
3b 范围、权重口径、阶段、每个能量项、weight leak 单列、total、rf_count、label）和
`results/appendix/study3_energy_terms.md`（可读表）。主配置的各阶段表也在
`results/main/study3_main_tables.md`；全部配置的全口径表在附录 A。

**5.5 两种权重口径** —— weights resident 和 weights in SRAM（reuse R = 4），每张表和
每张图里都有；权重两种口径都存储（漏电单列）；两口径只差 weight read。

**5.6 标签** —— 所有能量数字是 **projected**；单位单价是 **simulated**（CACTI 300 K
LSTP；360 K LSTP sensitivity）或 **characterized**（E_AC / E_MAC / E_HOP）；SOP、
spike、事件、hop 计数和模型规模是 **measured**；t_inf 是 **projected**。

## 6. 假设与说明

- Step 1 引用 Study 2B Item 2 的打包记账（按 `(spike, 目标核)` 分组，事件触发）。
  Study 3 每步读窗口，所以按第 2 节的两种分组每步计数；64-bit 字打包（每次字读 = 一次
  访问）相同。
- delay 模型的 hidden1 placement（64 核 × 4）是为本分析选的；hidden2 是 Study 2B 的
  mix90；LIF/MC 是 Study 1 的顺序 placement；输出神经元按 Study 1 规则。
- 权重在 SRAM 里放在目标核的 SRAM；字只在 (源神经元, 目标核) 组内拼。
- 权重 bit 数（来自非延迟参数计数）含 bias 和 BN 参数；权重读只按突触权重计。
- 漏电：8 KB bank（300 K LSTP）的 2.931 pW/bit 线性乘到每个存储位——projected 外推，
  权重部分单列。RF 漏电按整个 256 B bank 计。360 K LSTP sensitivity 用 3.773e-11 W/bit。
- state 字数、RF banks 按核取整。
- Event-triggered：按权重是否非零判断；三个模型所有权重都非零；闭式衰减的算术不计。
- delay 模型的神经元是 LIF（朴素 LIF，无自适应阈值），所以事件触发对它也精确。
- 3a 之后 D 表只算 hidden2 核用的 54×54（17,496 bit）+ 2-bit 残差（131,072 bit）
  = 148,568 bit。
- 3e：延迟机制 54 个目标核（含自身）、发包 53 个；方法 b 的 queue entry = 14 bit、
  4 条/字、queue 容量按每核跨样本最大峰值；queue 放 RF；方法 b 取代源窗口。
- `t_inf` 用 F = 2 GHz（Study 1 设定）；LSTP 访问时间 1.084 ns 是时钟频率 limitation：
  单周期访问下时钟上限约 0.92 GHz（SRAM）/ 1.56 GHz（RF）（见第 1 节）。
- 所有能量都是每次推理（2,264 个测试样本的平均）。

## 7. 文件与复现

| 文件 | 内容 |
|---|---|
| `results/main/unit_energies.json` + `cacti/` | Step 2 单价：300 K itrs-lstp、360 K itrs-lstp sensitivity（hp 文件保留作参考）、配置与输出 |
| `results/study3_baseline.json` | Step 1 baseline，全部配置，weight leak 单列 |
| `results/study3_spike_counts_*.npz`、`study3_any_spikes_b2_mix90.npz` | 逐神经元 spike 计数（与延迟） |
| `results/study3_events.json`、`study3_events_perstep.npz`、`study3_state_words_perstep.npz` | 3c 事件计数与每步 state 字数 |
| `results/study3_comm_all_layers.json` | 3d unmerged / merged comm（全层） |
| `results/main/study3_3e_D_mix90.npy`、`study3_3e_queue_peak.npy` | B2 的 D 表（64×64）、3e queue 每核峰值 |
| `results/main/study3_3e_reads.json` / `.npz` | 3e 逐核逐时间步读（方法 a / b） |
| `results/main/study3_3e_queue.json` | 3e 方法 b queue：逐时间步写/读 |
| `results/study3_stages.json` | baseline → 3a → 3b → 3c → 3d → 3e（a）/ 3e-b，全部配置，带 `_notes` |
| `results/appendix/study3_energy_terms.csv` / `.md` | 长表形式的能量项表 |
| `results/appendix/study3_stage_tables.md` | 全部配置的各阶段全口径表（附录 A） |
| `results/main/study3_main_tables.md` | 主配置的各阶段表 |
| `results/main/study3_summary.md` / `results/main/study3_sensitivity_360K.json` | 汇总表与 sensitivity 表 |
| `figs/main/*.png`, `figs/appendix/*.png` | 12 张 waterfall 图 |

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

