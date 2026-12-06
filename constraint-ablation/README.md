# 约束的抽除

> **中文题名**：约束的抽除：有限容量下的塌陷动力学
> **English**：Constraint Ablation: Collapse Dynamics under Finite Capacity
> **slug**：`constraint-ablation`
> **状态**：方法论文草稿（C 级）；未编号、未发布、不入合集。

---

## 1 体裁（已定）

| 项 | 决定 |
|---|---|
| 体裁 | **方法论文（理论档）**，不是书 |
| 节数 | 15 节，一节一条结果 |
| 篇幅 | 3—5 万字（目标），不超 6 万 |
| 证据等级 | 默认 **C**；有独立案例升 B；**不追 A**（A 要可复算量 + 有界预测） |
| 附录 | A 形式化／B 测量规程与台账／C held-out／D 干预表／E 代码与图／F 缺口 |
| 与系列 | 独立产物；暂不占论文序号；若入册，按 `_zenodo/registry.json` 追加 |
| 发布 | 未定；先在本地成型，不碰 DOI |

**一句话主张**：把“第三领域”的失败，写成“理想化被逐条抽掉时，哪一条先塌”的动力学；只给方向与条件，不给时刻与幅度。

## 2 边界（写死在前面）

- 只覆盖**共享状态**的塌陷；不相交系统（可并行、可分离）记 N/A。
- 四轴（\(\kappa,\rho,\tilde\sigma,\theta\)）+ 四开关（\(M,L/G,A,N\)）+ 输出 \(\mathbf{w}\)；七区是嵌套，不是分块。
- 方向可干预；幅度要负责。没有可复算量，不写“哪一年、多少人”。

## 3 目录契约

```
constraint-ablation/
├── README.md               # 本文件：体裁、边界、目录
├── source/paper.md         # 唯一正文来源（15 节）
├── docs/
│   ├── THEORY.md           # 理论长稿（已迁入）
│   ├── PROTOCOL.md         # 测量规程
│   ├── HELDOUT.md          # 5 个 held-out
│   └── INTERVENTIONS.md    # 预注册干预
├── assets/figures/         # 相图、homotopy 图、npy
├── data/                   # 案例台账（CSV，待建）
├── analysis/               # 模型与相图脚本（待建）
├── versions/CHANGELOG.md
└── 校对清单.md
```

- `source/paper.md` 是唯一正文；`docs/` 是工作长稿，不直接进 release。
- 派生件只存一处：图在 `assets/figures/`，台账在 `data/`，构建产物以后进 `output/`、`release/`。
- 不建 `_temp/`、`notes/`、`PLAN.md`。

## 4 下一步

1. 把 `docs/` 压成 `source/paper.md` 的 15 节（先结构，后论证，再文字）。
2. 核 `docs/HELDOUT.md` 的 5 例；先核例 3（\(A=1,N=0\) 候选）。
3. 建 `data/cases.csv` 台账，按 `docs/PROTOCOL.md` 的字段填。
4. 有独立案例后，把 C 升 B；不追 A。
