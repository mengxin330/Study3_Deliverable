# Study 3 — 提出机制的能量（纯分析）

Study 3（导师 email 5 Part 2）是分析型估算：不写 RTL、不训练模型，用已有的训练好的
checkpoint 及其 spike trace。所有数字都是**每次推理**，在 2,264 个 SHD 测试样本上平均
（T = 100）。三个模型：**delay model（model B 2-bit，来自 Study 2B）**、**multi-compartment
model（MC）**、**LIF model**，都在 T = 100、单层 90 % placement（mix90）上。

五个步骤：Step 1 baseline（第 3 节）→ Step 2 单位能量（第 1 节）→ Step 3 机制 3a–3d
（第 4 节）→ Step 4 报告（第 5 节）。

## 1. 单位能量（Step 2）

CACTI 7.0（[HewlettPackard/cacti](https://github.com/HewlettPackard/cacti)），45 nm，
360 K。scratch RAM 类型（无 tag array）、1 个读写端口、block size 8 字节（64-bit 字）、
associativity 1。

| 结构 | 读 pJ | 写 pJ | 访问 ns | 漏电 mW |
|---|---|---|---|---|
| 8 KB SRAM（64-bit 字） | 7.19637 | 7.39339 | 0.2936 | 11.0621 |
| 256 B RF（scratch RAM，64-bit 字） | 1.39656 | 1.50818 | 0.1668 | 0.383067 |

- **标签：simulated**（CACTI）。360 K 是 CACTI 示例配置的默认值；300 K 时漏电是
  4.82461 mW（SRAM）/ 0.16707 mW（RF），访问能量不变。300 K 只作敏感性对照；采用值是
  360 K。
- CACTI 没有 register-file 模型；256 B 的 register file 用 256 B scratch RAM
  （64-bit 字、1 个读写端口）建模。
- 下文用的 SRAM 每比特漏电：11.0621 mW / 65,536 bit = 168.8 nW/bit；RF 漏电 0.383067 mW
  每个 256 B bank。
- 引文单价（**characterized**，与 Study 1 引用的值相同）：E_AC = 0.9 pJ/突触操作、
  E_MAC = 4.6 pJ/神经元 MAC、E_HOP = 3.5 pJ/hop。

## 2. 为什么是 8 个口径

三个二选一全部平铺汇报——2 种分组 × 2 种 fast-tier 范围 × 2 种权重口径——不指定
"主口径"。

**分组（2）**：老师的 Item 2 记账把每次读取按 `(spike, 目标核)` 分组。但 Study 3 里
spike 窗口是**每一步都要查的**：窗口每步移入一个新位，一个偏移量指向的位每一步都是新位
——所以 spike 触发式的分组不再适配窗口读取。于是保留"组"的形状但改成每步计数，做两种
分组：**按 (源神经元, 目标核) 分组**是 `(spike, 目标核)` 的每步对应——一组 = 一个源
神经元 × 一个目标核，字只在组内拼（延迟表 `ceil(6k/64)` 字；k 个窗口查询 = 1 字）；
**按目标核分组**是每组 = 一个目标核，可以在目标核内跨源神经元拼字，字利用率更高
（10 个 6-bit 延迟/字、32 个 2-bit 残差/字、64 个窗口位/字）。两种分组包住同一次每步
扫描的两个极端：源神经元分组 = 保守（不跨源拼字），目标核分组 = 利用率更高。

**fast-tier 范围（2）**：3b 把 spike 窗口和 neuron state 搬进 register file。因为窗口
每步都查——延迟表也每步都查——所以再加一个把延迟表（B 2-bit：D + 2-bit 残差）也搬进
RF 的变体：`wsd`，和老师原文的 3b（只搬窗口+state，`ws`）并列。

**权重口径（2）**：weights resident（不读，0）和 weights in SRAM（reuse R=4，严格逐连接：
每个权重 `(i,j)` 读 `ceil(u_ij/4)` 次，`u_ij` = 源神经元 i 的 spike 数）。

**故 delay model 共 2×2×2 = 8 个口径。** LIF / MC 没有窗口也没有延迟表，两种分组、
两个 fast-tier 范围数值相同，只有两种权重口径（各 2 个）。12 张唯一的 waterfall 图
同等地位汇报。

## 3. Step 1 baseline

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
  组 `ceil(k_c/2)` 字。weights resident：不计权重读。
- leak = (state + delay + 窗口副本 + 若在 SRAM 的权重) × 168.8 nW/bit × t_inf
- 通信：unmerged 包、全层：hidden1 的 spike 发给每个持有 hidden2 神经元的核；hidden2
  的 spike 发给每个持有 hidden2 或输出神经元的核；hops 按目标核求和。
- 64-bit 字打包：每字 10 个 6-bit 值、32 个 2-bit 残差、64 个窗口位、2 个 32-bit 状态、
  2 个 32-bit 权重。

**Baseline 能量**（µJ/推理）：

| 模型 | 分组 | 权重 | synaptic | neuron | state | 延迟 | 窗口 | 权重 | leak | comm | **total** |
|---|---|---|---|---|---|---|---|---|---|---|---|
| delay | target | resident | 3.432 | 0.236 | 0.395 | 4.734 | 0.737 | 0.000 | 6.244 | 6.495 | **22.273** |
| delay | target | SRAM R=4 | 3.432 | 0.236 | 0.395 | 4.734 | 0.737 | 3.838 | 34.551 | 6.495 | **54.419** |
| delay | source | resident | 3.432 | 0.236 | 0.395 | 11.054 | 9.948 | 0.000 | 6.244 | 6.495 | **37.804** |
| delay | source | SRAM R=4 | 3.432 | 0.236 | 0.395 | 11.054 | 9.948 | 3.838 | 34.551 | 6.495 | **69.949** |
| LIF | — | resident | 4.235 | 0.324 | 0.544 | 0 | 0 | 0.000 | 0.142 | 3.679 | **8.924** |
| LIF | — | SRAM R=4 | 4.235 | 0.324 | 0.544 | 0 | 0 | 4.744 | 38.027 | 3.679 | **51.553** |
| MC | — | resident | 4.716 | 2.591 | 4.108 | 0 | 0 | 0.000 | 1.379 | 4.807 | **17.602** |
| MC | — | SRAM R=4 | 4.716 | 2.591 | 4.108 | 0 | 0 | 5.257 | 50.517 | 4.807 | **71.996** |

## 4. Step 3 — 机制（累积，一次加一个）

### 3a. Core-pair delays（model B 2-bit，来自 Study 2B）
- 延迟存储：393,216 → 155,648 bit（D：64×64×6 = 24,576；残差：65,536 × 2 = 131,072）。
- 延迟读：按目标核分组 237,200 字/推理（每步 2,372）；按 (源神经元, 目标核) 分组
  1,674,000 字/推理（每步 16,740）；窗口读不变。
- 变化：延迟读、leak（延迟位）。在 (源神经元, 目标核) 分组下延迟读升高
  （15,360 → 16,740 字/步），因为 D（每 (源核, 目标核) 1 字）和残差（每 (源神经元,
  目标核) 组 1 字）各自要占字。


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

### 3b. Fast tier（两个范围）
- `ws`：spike 窗口 + neuron state 进 register file。
- `wsd`：同上，再加上 B 2-bit 延迟表（D + 残差）进 register file。
- RF：每核多个 256 B bank，按核取整：delay 442（ws）/ 512（wsd）、LIF 63、MC 125 个 bank。
- 单价：1.39656 / 1.50818 pJ 每 64-bit 字读/写；RF 漏电 0.383067 mW 每 256 B bank
  （360 K）。搬走的数据不再计 SRAM 漏电；RF 漏电按整个 bank 计。
- 变化：窗口 / state（以及 wsd 的延迟）按 RF 单价读；leak。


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
- 事件 = 神经元在某步**收到至少一个经非零权重到达的 spike**（三个模型的所有连接权重
  都非零，已检查）。
- delay 模型：hidden1 — 该步有任何 input spike；hidden2 — 该步有任何 hidden1 spike
  （前馈）或任一 hidden2 spike 在 `t0 + 1 + d_ij` 到达（d 来自 effective_delays()；
  行 i = 目标，列 j = 源）。
- LIF / MC：hidden1 — 有任何 input spike；hidden2 — 有任何 hidden1 spike。
- 每推理更新次数：38,589 / 53,055 / 53,073，而 clock-driven 是 51,200 / 70,400 /
  70,400（三个模型都少 24.6 %）。跳过的更新数：12,611 / 17,345 / 17,327。
- state 字数/步/核 `ceil(u_c·d_state/2)`；每推理 20,786 / 28,086 / 212,293 字。
- 变化：neuron = 更新次数 × d_state × E_MAC；state 按 RF 单价（在 3b 之后）。跳过步的
  闭式衰减对 LIF 和 MC 神经元精确（delay 模型的神经元也是 LIF，同样精确）；它的
  O(1)/gap 算术不计。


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

### 3d. Merged packets（全层）
- 每个 (sample, step, layer, 源核) 一个包，发给该层的每个目标核；层覆盖与 unmerged
  baseline 相同（hidden1 + hidden2）。
- 通信：delay 6.495 → 4.058；LIF 3.679 → 1.727；MC 4.807 → 1.976 µJ。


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

**累积阶段总能量**（µJ/推理；3b/3c/3d 给 ws / wsd；LIF 和 MC 没有延迟表，wsd = ws）：

| 模型 | 分组 | 权重 | baseline | 3a | 3b ws / wsd | 3c ws / wsd | 3d ws / wsd |
|---|---|---|---|---|---|---|---|
| delay | target | resident | 22.273 | 18.035 | 17.996 / 16.637 | 17.920 / 16.561 | 15.483 / 14.124 |
| delay | target | SRAM R=4 | 54.419 | 50.181 | 50.142 / 48.783 | 50.066 / 48.706 | 47.629 / 46.269 |
| delay | source | resident | 37.804 | 37.586 | 30.124 / 20.431 | 30.047 / 20.355 | 27.610 / 17.918 |
| delay | source | SRAM R=4 | 69.949 | 69.732 | 62.269 / 52.577 | 62.193 / 52.501 | 59.756 / 50.064 |
| LIF | — | resident | 8.924 | 8.924 | 9.247 | 9.140 | 7.188 |
| LIF | — | SRAM R=4 | 51.553 | 51.553 | 51.876 | 51.770 | 49.817 |
| MC | — | resident | 17.602 | 17.602 | 15.103 | 14.264 | 11.433 |
| MC | — | SRAM R=4 | 71.996 | 71.996 | 69.497 | 68.658 | 65.827 |

## 5. Step 4 — 报告

**5.1 Waterfall 图** —— `figs/`，12 张（全部配置、同等地位）：delay：2 分组 × 2 个
3b 范围 × 2 权重口径 = 8 张；LIF 和 MC：各 2 张权重口径。每张图是
baseline → after 3a → after 3b → after 3c → after 3d（阶段总能量，带与上一阶段的差）。
文件名：`<model>__<grouping>__3b-<ws|wsd>__weights-<resident|sram_r4>.png`。

**5.2 每个能量项的表** —— `results/study3_energy_terms.csv`（长表，96 行：模型、
分组、3b 范围、权重口径、阶段、每个能量项、total、rf_count、label）和
`results/study3_energy_terms.md`（可读表）。

**5.3 两种权重口径** —— weights resident 和 weights in SRAM（reuse R = 4），在每张表
和每张图里都有。

**5.4 标签** —— 所有能量数字是 **projected**；单位单价是 **simulated**（CACTI 360 K）
或 **characterized**（E_AC / E_MAC / E_HOP）；SOP、spike、事件、hop 计数和模型规模
是 **measured**；t_inf 是 **projected**。

## 6. 假设与说明

- 邮件 Step 1 说 "use the packed accounting from Item 2"。Item 2 按 `(spike, 目标核)`
  分组（事件触发）；Study 3 因为 spike 窗口每步都要读，按第 2 节的两种分组每步计数。
  64-bit 字打包（每次字读 = 一次访问）相同。
- delay 模型的 hidden1 placement（64 核 × 4）是为本分析选的；hidden2 是 Study 2B 的
  mix90；LIF/MC 是 Study 1 的顺序 placement；输出神经元按 Study 1 规则。
- 权重在 SRAM 里放在目标核的 SRAM；字只在 (源神经元, 目标核) 组内拼。
- 权重 bit 数（来自非延迟参数计数）含 bias 和 BN 参数；权重读只按突触权重计。
- 漏电：8 KB bank（360 K）的 168.8 nW/bit 线性乘到每个存储位——projected 外推。
  RF 漏电按整个 256 B bank 计。
- state 字数按核取整；RF bank 按核取整。
- 事件触发：按权重是否非零判断；三个模型所有权重都非零。闭式衰减的算术不计。
- delay 模型的神经元是 LIF（朴素 LIF，无自适应阈值），所以事件触发对它也精确。
- 所有能量都是每次推理（2,264 个测试样本的平均）。

## 7. 文件与复现

| 文件 | 内容 |
|---|---|
| `results/unit_energies.json` + `cacti/` | Step 2 单价、CACTI 配置与输出 |
| `results/study3_baseline.json` | Step 1 baseline，8 个口径，带 `_notes` |
| `results/study3_spike_counts_*.npz`、`study3_any_spikes_b2_mix90.npz` | 逐神经元 spike 计数（与延迟） |
| `results/study3_events.json`、`study3_events_perstep.npz`、`study3_state_words_perstep.npz` | 3c 事件计数与每步 state 字数 |
| `results/study3_comm_all_layers.json` | 3d unmerged / merged comm（全层） |
| `results/study3_stages.json` | baseline → 3a → 3b → 3c → 3d，全部配置，带 `_notes` |
| `results/study3_energy_terms.csv` / `.md` | 每个能量项的表 |
| `figs/*.png` | 12 张 waterfall 图 |

复现（DelRec 的 Python 环境，`D:\DelRec`）：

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
