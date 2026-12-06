# 约束的抽除

> **中文**：约束的抽除——有限容量下的塌陷动力学（一份研究纲领）
> **English**：Constraint Ablation — Collapse Dynamics under Finite Capacity (A Research Program)
> **slug**：`constraint-collapse`
> **状态**：研究纲领骨架；未发布、未编号、不入合集。

---

## 1 体裁（已定）

| 项 | 决定 |
|---|---|
| 体裁 | **研究纲领**（program book），不是专著 |
| 结构 | 5 部分 × 3—4 章，共 17 章；**豁免**专著 22—28 章的骨架 |
| 章骨架 | 主张 → 模型 → 案例 → 反例 → 规程 → 带走（六段，不是专著的八段） |
| 篇幅 | 12—18 万字，不追大部头 |
| 等级 | 默认 **C**；有独立案例升 B；**不追 A** |
| 与系列 | 独立产物；暂不占论文序号；不入合集；不碰 DOI |
| 一句话 | 把“第三领域”的失败，写成“理想化被逐条抽掉时，哪一条先塌”的动力学；只给方向与条件。 |

**为什么是“纲领”而不是“专著”**：它不提供完备理论，只提供一套可检验的提问、一张相图、一组规程与停止规则；它的价值在“可被接手”，不在“自成体系”。

## 2 边界（写死在前面）

- 只覆盖**共享状态**的塌陷；不相交系统记 N/A。
- 四轴（\(\kappa,\rho,\tilde\sigma,\theta\)）+ 四开关（\(M,L/G,A,N\)）+ 输出 \(\mathbf{w}\)；七区是嵌套，不是分块。
- 方向可干预；幅度要负责。没有可复算量，不写“哪一年、多少人”。

## 3 目录契约

```
constraint-collapse/
├── README.md               # 体裁、边界、目录
├── source/
│   ├── book.json           # 元数据（已建）
│   ├── parts.json          # 5 部分 17 章（已建；章文件待写）
│   └── ch01.html …         # 正文（待写）
├── docs/
│   ├── THEORY.md           # 理论长稿
│   ├── PROTOCOL.md         # 测量规程
│   ├── HELDOUT.md          # 5 个 held-out
│   └── INTERVENTIONS.md    # 预注册干预
├── assets/figures/         # 相图、homotopy 图
├── data/                   # 案例台账（待建）
├── analysis/               # 模型与相图脚本（待建）
├── versions/CHANGELOG.md
└── 校对清单.md
```

- `source/` 是唯一正文来源；`docs/` 是工作长稿，不直接进 release。
- 构建脚本（`build_book.py` / `build_epub.py` / `build_markdown.py` 三行薄壳 + `build_config.py`）待正文成形后从 bookkit 接入；现在不建空壳。
- 不建 `_temp/`、`notes/`、`PLAN.md`。

## 4 章目

| 部分 | 章 |
|---|---|
| 一　真空球 | 1 第三领域的失败：从统一到分类；2 基模型；3 七条理想化与退化算子 |
| 二　四轴 | 4 容量 κ；5 反身 ρ；6 选择 σ̃；7 快慢 θ |
| 三　四开关 | 8 语义 M 与分层 L/G；9 不对称 A；10 操作非对易 N；11 代价归属 w |
| 四　七区与动力学 | 12 七区与嵌套；13 动力学；14 数值骨架、边界与反例 |
| 五　纲领 | 15 测量规程与台账；16 held-out 与干预；17 边界与停止规则 |

## 5 下一步

1. 按 `docs/THEORY.md` 压出 ch01—ch17（先结构，后论证，再文字）。
2. 核 `docs/HELDOUT.md` 的 5 例；先核例 3（\(A=1,N=0\) 候选）。
3. 建 `data/cases.csv`，按 `docs/PROTOCOL.md` 填。
4. 正文成形后再接构建脚本；发布另定。
