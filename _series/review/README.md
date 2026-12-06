# 审阅工作区（当前）

> 这里只放**还有用**的账：AGENTS 引用的报告、还能重跑的工具、还没做完前的事故记录。
> 会话交接类文档（NEXT / HANDOFF / OUTLINE / COHERENCE / FIX-PLAN）已于 2026-12-05 删除，见 `DELETIONS.md`；当前状态看 `AGENTS.md §10`。

| 文件 | 内容 | 状态 |
|---|---|---|
| `REPORT-2026-11.md` | 总报告：全局诊断、四类体裁深审、知识网络、修单 | 历史（数字为当时值） |
| `ITEMS.md` | 23 件逐件报告（8 轴评分 + 结构/论证/叙事/视觉/网络） | 历史 |
| `REVIEW-2026-11-12.md` | 七维审阅账（内容／结构／风格／用语／文献／互引／外部进展） | 历史 |
| `PLAN-ARCHIVE.md` | 已执行的论文 PLAN 存档 | 历史 |
| `CITATION-AUDIT.md` | 文献抽样核对（36/468，OpenAlex／Crossref） | 历史 |
| `OPENAI-MATH-SCAN.md` + `EXACT-CONSTANTS.md` + `evidence/` | 外部语料 openai/math 的扫描、22 条精确常数、原始 JSON | 记录（数据可复算） |
| `ABLATION-PROTOCOL.md` | 消融分类的测量规程：参数表、判定树、台账字段、升级规则 | **现行** |
| `ABLATION-HELDOUT.md` | 5 个 held-out 预测（读前写死，读后核） | **现行（待核）** |
| `ABLATION-INTERVENTIONS.md` | 预注册干预表：方向、条件、谁付、失败线 | **现行** |
| `ABLATION-2026-12.md` | 反向分类草案：真空球 → 逐条抽约束 → 塌陷签名 → 类→干预 | 草稿（C 级） |
| `third-domain/` | 第三领域评估的三份原始对话与一次否决（含 A.8 勘误指针） | 历史（不主张） |
| `archive-notes/` | 2025-11-25 勘误、发布前清单、复核回应 | 记录 |
| `LESSONS-viz-console.md` | 可视化阅读台的工程经验（按"下次会再犯"排序） | 现行 |
| `SELF-CHECK.md` | 大改后的自检清单（AGENTS §3-12 引用） | **现行** |
| `DELETIONS.md` | 删除账（每次删除一行） | **现行** |
| `estimability-beta.csv` / `estimability-rho.csv` | β 与 ρ̂ 的读数（`_series/tools/estimability.py` 产出） | **现行**，供 `spec/PROGRAM.md` 引 |
| `audit_series.py` | 全系列取数脚本（可重跑；输出被删，需要时再生成） | 工具 |

## 已删（2026-12-05）

`NEXT.md`、`HANDOFF.md`、`OUTLINE.md`、`data.json`、`FIX-PLAN.md`、`COHERENCE.md/.json`、
`PAPER16-ESTIMABILITY.md`、`estimability-beta.svg`（论文十六撤销后的孤儿图）。

理由见 `DELETIONS.md` 每行；原则是**结论留在 AGENTS／spec／各仓 CHANGELOG，进程流水不留**。
