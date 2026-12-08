# 真空球 · The Vacuum Sphere

> **把理想一条条抽掉，看真实世界先塌在哪里——四轴、四开关与七区的反向分类**
>
> **Ablating the Idealizations, One by One — Reverse Classification into Four Axes, Four Switches, and Seven Zones (A Direction-Only Program)**
>
> 35 章 / 7 部分 / 23 图（含 2 张整页图版）/ 238,224 汉字 · 印刷版 506 页 A4 · 电阅版 657 页 B5
> 状态：已发布（GitHub）；DOI 未申请。前置 5 件（总纲、导论、怎么读、速查、时间线）。

---

## 中文

这本书不主张“第三领域”的统一理论，也不主张同调。全书七部分、三十五章，做三件事。

**第一，先造一个没有约束的真空球（S0），把九条理想化一条条抽掉。** 抽除是组合，不是一章扎一个洞；每一次抽除都要回答两句：抽掉的是哪一条？哪条预言先破？

**第二，把落点写成图。** 容量、反身、选择、快慢四条轴，不可通约、不对称、非对易、层级四个开关，加上代价归属向量，给出七个区与两个空白格；上界统计力学与下界美学之间的领域，因此不是被同一个机制解释，而是在同一张相图上各居其位。

**第三，把这张图变成可判的东西。** 一条判定树、一个能跑的核对器、一条事先写下的失败线。

四层得到什么。**分类**：七区与三十四行台账，每行带 A／B／C 等级，结论强度不超过证据强度。**代数**：消融构成带单位元的幂等半群，有稳定子与轨道，商是带窟窿的半格，分类命题 18.2 由脚本逐格机核。**谱系**：让出、弱回响、强回响三代可记，复刻不算回归。**工程**：八例失败学案卷、七页决策卡、一个断网可用的沙盘；每章一个人物、一笔账，写明谁在承担代价。

不做什么。不做统一理论、不做预测、不做处方、不做宣言；不给年份与幅度，不把方向写成幅度，不把载体当案例，不跨层比读数。只给方向、条件与干预的把手。作用域写死：**只覆盖共享状态的塌陷**，不相交系统记 N/A。它是一份研究纲领，不是一部专著。

## English

This is not a unified theory and not a claim of homology. Seven parts, thirty-five chapters, three moves.

**First, build a constraint-free vacuum sphere (S0), then ablate nine idealizations one by one.** Ablation is combinatorial, not one hole per chapter; each ablation must answer two questions: which idealization was removed, and which prediction breaks first?

**Second, write the landing points as a diagram.** Four axes (capacity κ, reflexivity ρ, selection σ̃, pace θ), four switches (incommensurability M, asymmetry A, non-commutativity N, layers L/G), and an output vector (who pays, w) give seven zones plus two holes. Domains between statistical mechanics (upper bound) and aesthetics/hermeneutics (lower bound) are therefore not explained by one mechanism; they occupy positions on one phase diagram.

**Third, make the diagram checkable.** A decision tree, a runnable checker, and a failure line written down in advance.

Four layers. **Classification**: seven zones and a 34-row ledger, every row graded A/B/C; conclusion strength never exceeds evidence strength. **Algebra**: ablations form an idempotent monoid with identity; stabilizer and orbit; the quotient is a semilattice with holes; proposition 18.2 is machine-checked cell by cell. **Lineage**: yielding, weak and strong reverberation across three generations; replication is not reversion. **Engineering**: eight failure case files, seven decision cards, an offline sandbox; one person and one bill per chapter, naming who carries the cost.

What it does not do. No unified theory, no prediction, no prescription, no manifesto; no dates, no magnitudes; direction is not written as magnitude, carriers are not cases, readings are not compared across layers. Directions, conditions and intervention handles only. Scope is fixed: **collapse of shared states only**; disjoint systems are recorded N/A. It is a research program, not a monograph.

---

## 结构 / Structure

| 部分 | 章 | 内容 |
|---|---|---|
| 一 真空球 | 1—3 | 零点、九条理想化、上界与下界、作用域 |
| 二 轴怎么量 | 4—9 | 分层记账；κ／ρ／σ̃／θ；四轴合看 |
| 三 四开关与输出 | 10—15 | M／A／N／L·G／w；开关合看 |
| 四 代数 | 16—20 | 算子、稳定子与轨道、划分与窟窿、判定树与核对器、最小模型 |
| 五 演化 | 21—25 | 跳跃、漂移、锁死、开维、图会动、谱系 |
| 六 前沿 | 26—31 | 大模型与 Agent、推荐、供应链、稳定币、医疗 AI、九问 |
| 七 边界与收束 | 32—35 | 反例清单、同名不同物、不主张什么、停止与接手 |

前置 5 件（总纲、导论、读法、速查、时间线）；后置 5 篇（结语、失败学案卷、术语表、案例索引、参考文献）；附录 A—F（形式化与证明、数据与复现、协议与稳健性、可证伪登记簿、工具与清单、证据与数据缺口）。

## 校次（四道可跑的关）/ Four runnable checks

```bash
python _series/lint/lint.py --item constraint-collapse   # 0 error 0 warn
python analysis/tree_check.py                            # 台账 vs 两棵判定树
python analysis/classify.py                              # 命题 18.2：16 格逐格比对
python analysis/xref.py && python analysis/numbers.py    # 引用与数字一致性
```

## 工作台 / Workbench

`assets/constraint-collapse-station.html`：单文件、零外链、断网可用。与系列同壳（顶栏 54px、三栏全屏）。中心展品是 **16 格超立方**（命题 18.2 的实物）：六個旋转平面的真 4D、开关折叠动画、缩放平移、参数点轨迹、案例叠加、移动端手势；另有四轴滑块沙盘、34 行台账、九问清单。JS 树逐行移植 `analysis/classify.py`，页内自检显示十六格逐格比对；打印回退为图 9.3 静帧。

## 重建 / Build

```bash
python build_book.py --pdf        # 印刷版 A4
python build_book.py --ereader --pdf
python build_epub.py && python build_markdown.py
bash scripts/validate.sh && bash scripts/release.sh
```

## 边界 / Scope

只覆盖共享状态的塌陷；不相交系统记 N/A。不称“第三领域”、不称“同调”、不写宣言、不追 A 级证据。

## 许可 / License

正文与图：CC BY 4.0；代码（`analysis/`、`scripts/`）：MIT。见 `LICENSE`。
