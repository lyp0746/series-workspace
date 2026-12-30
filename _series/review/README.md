# 审阅工作区（当前）

> 这里只放**还有用**的账：AGENTS 引用的报告、还能重跑的工具、还没做完前的事故记录。
> 会话交接类文档（NEXT / HANDOFF / OUTLINE / COHERENCE / FIX-PLAN）已于 2026-12-05 删除；2026-11 的旧报告（总报告、逐件报告、七维审阅账、PLAN 存档、阅读台经验）已于 2026-12-30 删除，见 `DELETIONS.md`；当前状态看 `AGENTS.md §10`。

| 文件 | 内容 | 状态 |
|---|---|---|
| `CITATION-AUDIT.md` | 文献抽样核对（36/468，OpenAlex／Crossref；`_series/tools/audit_citations.py` 可重跑） | 记录 |
| `../constraint-collapse/` | 研究纲领（约束的抽除）：理论、规程、held-out、干预；书骨架已建 | **现行** |
| `archive-notes/` | 2025-11-25 勘误、发布前清单、复核回应 | 记录 |
| `SELF-CHECK.md` | 大改后的自检清单（AGENTS §3-12 引用） | **现行** |
| `DELETIONS.md` | 删除账（每次删除一行） | **现行** |
| `estimability-beta.csv` / `estimability-rho.csv` | β 与 ρ̂ 的读数（`_series/tools/estimability.py` 产出） | **现行**，供 `spec/PROGRAM.md` 引 |
| `audit_series.py` | 全系列取数脚本（可重跑；输出被删，需要时再生成） | 工具 |

## 已删（2026-12-30）

`REPORT-2026-11.md`、`ITEMS.md`、`REVIEW-2026-11-12.md`、`PLAN-ARCHIVE.md`、
`COHERENCE.md/.json`、`LESSONS-viz-console.md`、`../tools/{make_explorers,inject_formula_lab,zenodo_add_console}.py`、
`../../_zenodo/resolution-grain.PENDING.md`、`../../_tmp_fix.log`、根目录 `_patch_skills*.py`（9 个一次性改写脚本）。
理由见 `DELETIONS.md` 每行；现状一律以 `_series/lint/REPORT.md`、`AGENTS.md §10`、各仓 `versions/CHANGELOG.md` 为准。

## 已删（2026-12-09）

`_series/content/`（旧稿碎片）、`_series/review/evidence/`（审阅截图与备份）、
`_series/review/EXACT-CONSTANTS.md`、`_series/review/OPENAI-MATH-SCAN.md`、
`_series/cases/case_douyin_three_kingdoms.md`、`_series/review/archive-notes/third-domain/`、
`_series/lint/BASELINE-2026-10-28.md`、`_series/lint/WORKLOG.md`。
理由见 `DELETIONS.md` 每行；结论留在 spec／各仓 CHANGELOG／lint REPORT。

## 已删（2026-12-05）

`NEXT.md`、`HANDOFF.md`、`OUTLINE.md`、`data.json`、`FIX-PLAN.md`、`COHERENCE.md/.json`、
`PAPER16-ESTIMABILITY.md`、`estimability-beta.svg`（论文十六撤销后的孤儿图）。

理由见 `DELETIONS.md` 每行；原则是**结论留在 AGENTS／spec／各仓 CHANGELOG，进程流水不留**。