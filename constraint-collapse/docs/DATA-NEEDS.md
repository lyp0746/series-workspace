# 数据需求（DATA-NEEDS）

> 用途：把“缺读数”写成可执行的清单：要哪条序列、试过哪些端点、返回了什么、拿到之后能settle 什么。
> 纪律：不试就不写；试过就记 HTTP 状态与日期（2026-12-07）。取不到不编数。

## 1 已取到

| 区 | 序列 | 来源 | 规模 | 状态 |
|---|---|---|---|---|
| S4b | left-pad／pad-left 日下载 | `api.npmjs.org/downloads/range` | 4,351 天（2015-01-10—2026-12-08） | 已入账（保留比 2.7） |
| S4a | 鳕鱼两点（1%→10%；2007→2010 +69%） | 二手文献 | 2 点 | 已入账（算术，非序列） |

## 2 未取到（含试过的端点）

### S1 床位占用率序列

| 端点 | 结果 |
|---|---|
| `england.nhs.uk/statistics/statistical-work-areas/bed-availability-and-occupancy/` | **202**，空响应 |
| `.../bed-data-overnight/` | **202**，空响应 |
| `data.gov.uk/api/3/action/package_search?q=bed+occupancy` | **301**（跳转到 Find open data 首页，无 API 结果） |
| Eurostat `hlth_rhosday1_reg`（区域住院床日） | **413**（即使用 `geo=DE&time=2023&unit=NR` 仍 413） |
| Eurostat `hlth_co_inpst`（平均住院日）／`hlth_co_disch2`（出院人次） | 200，但 `geo=DE&time=2019` **无值** |
| Eurostat `hlth_rs_bds`（可用床位） | 200，有值（DE 2019，16 个组合） |

**结论**：床位（分母）能取，床日与住院日（分子）取不到。占用率算不出来。
**需要**：NHS England 月度 SitRep（床位占用，逐信托）或 OECD Health at a Glance 的 bed occupancy 表。
**拿到能settle**：\\(\\kappa=\\) 占用率/0.85 的**面板**，S1 从“两工具同向”升到“有序列”；并可测签名“等待随占用非线性”是否出现。
**门槛**：85%（King's Fund／NHS 惯例）。

### S4a 年度产卵生物量序列

| 端点 | 结果 |
|---|---|
| Wikipedia “Northern cod” | 无独立条目（长度 0） |
| `open.canada.ca` CKAN API | **200，但返回 `<title>Request Rejected</title>`**（WAF） |

**需要**：DFO 2J3KL 评估表的年度 SSB，或 RAM Legacy Stock Assessment 的同名序列。
**拿到能settle**：把两点反推换成直接算恢复半衰期；再拿 2010 年前拟合、2015—2020 样本外，才够 A。
**现有替代**：`analysis/cod_recovery.py`（两点算术，B）。

### S3 顺周期／评级读数

**需要**：主权或企业评级下调事件表＋同期利差序列（面板）。
**拦点**：评级机构数据多在后付费墙；FRED 需要 API key（本机无）。
**拿到能settle**：\\(\\rho>1\\) 的脉冲响应比与“次序依赖”的外部检验；S3 现在两行皆 C。
**成本最低的解锁**：一个 FRED API key（免费），可先取利差与降级窗口，评级事件表手录。

### 换路：别的平台的现成数据与现成研究

| 路 | 结果 |
|---|---|
| Kaggle API（`~/.kaggle/access_token`，`Authorization: Bearer`） | **200 可用**；候选：`kasima022/nhs-waiting-times-2021-to-august-2026`（408 KB）、`reaper0ai/nhamcs-2018-22`（2.5 MB）、`belbino/global-sovereign-debt-crisis-monitor`（2.2 MB）。**风险**：多为二手或合成数据，用前必须核出处，合成数据不进台账 |
| OpenAlex（无需钥匙） | **200 可用**，摘要可取（倒排索引）；已用来看方向 |
| 结论 | 数据侧改走“文献方向”，不再硬造序列；Kaggle 留作需要面板时的备选 |

### S2／S5／S6

不需要新数据：

- S2 是约定区，要的是判决规则与敏感性表（已有）；
- S5 是判等（\\(M\\)），要的是工具档位（已有）；
- S6 是结构事件，要的是要素清单（已有）。

## 3 记账

- 每取到一条序列，先在 `analysis/` 写脚本（含缓存与口径说明），再改台账行；**不许先改等级再找数**。
- 取不到的，留在本表；不进台账，不标等级。
- 端点与状态若变化（比如 NHS 站点恢复），重跑一次并更新日期。
