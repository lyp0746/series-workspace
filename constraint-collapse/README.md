# 约束的抽除

> **中文**：约束的抽除——有限容量下的塌陷动力学（一份研究纲领）
> **English**：Constraint Ablation — Collapse Dynamics under Finite Capacity (A Research Program)
> **slug**：`constraint-collapse`
> **状态**：研究纲领骨架；**章目未定**；未发布、未编号、不入合集。

---

## 1 体裁（已定）

| 项 | 决定 |
|---|---|
| 体裁 | **研究纲领**（program book），不是专著 |
| 结构 | 5 个部分**占位**；章目、章数、每部分几章**都未定** |
| 章骨架 | 主张 → 模型 → 案例 → 反例 → 规程 → 带走（六段） |
| 篇幅 | 不设上限；由领域分类与推演的长度决定 |
| 等级 | 默认 **C**；有独立案例升 B；**不追 A** |
| 与系列 | 独立产物；不占论文序号；不入合集；不碰 DOI |
| 一句话 | 把“第三领域”的失败，写成“理想化被逐条抽掉时，哪一条先塌”的动力学；只给方向与条件。 |

**为什么是“纲领”而不是“专著”**：它不提供完备理论，只提供一套可检验的提问、一张相图、一组规程与停止规则；价值在“可被接手”。

## 2 边界（写死在前面）

- 只覆盖**共享状态**的塌陷；不相交系统记 N/A。
- 四轴（\(\kappa,\rho,\tilde\sigma,\theta\)）+ 四开关（\(M,L/G,A,N\)）+ 输出 \(\mathbf{w}\)；七区是嵌套，不是分块。
- 方向可干预；幅度要负责。没有可复算量，不写“哪一年、多少人”。

## 3 目录（标准书仓）

```
constraint-collapse/
├── README.md               # 体裁、边界、目录
├── build_config.py         # FRONT/BACK 先留空；章目未定
├── build_book.py           # 三行薄壳（引擎在 bookkit）
├── build_epub.py
├── build_markdown.py
├── source/
│   ├── book.json           # 元数据
│   ├── parts.json          # 5 部分占位，chapters 为空
│   └── README.md           # 正文命名与待写清单
├── docs/                   # 理论长稿、规程、held-out、干预
├── assets/
│   ├── css/                # 已从系列模板复制
│   ├── figures/            # 相图、homotopy 图
│   └── svg/                # 待建（封面/图件）
├── interactive/            # 待建
├── analysis/               # 模型与相图脚本（待建）
├── data/                   # 案例台账（待建）
├── scripts/                # build/validate/release（已接，薄壳）
├── versions/CHANGELOG.md
└── 校对清单.md
```

**没有锁死的东西**：章目、章数、部分划分、FRONT/BACK 清单。`parts.json` 只是五个占位；写正文时按“一个机制一章”生长，最后再编号。

## 4 下一步

1. 先做领域分类与推演（26 件 + 外部），把机制写成条目，不急着定章。
2. 核 `docs/HELDOUT.md` 五例；先核例 3（\(A=1,N=0\)）。
3. 建 `data/cases.csv`，按 `docs/PROTOCOL.md` 填。
4. 正文成形后再补 `source/ch*.html`、FRONT/BACK、封面与构建。
