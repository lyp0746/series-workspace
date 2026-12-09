# 数字总表（NUMBERS）

> 用途：正文里的“几个”一律以此表为准；换版只改这一张表，再让 `analysis/numbers.py` 核一遍。
> 快照：2026-12-08。列的“取法”是复核命令，不是形容词。

| 项 | 值 | 取法 |
|---|---|---|
| 部分 | 7 | `source/parts.json` |
| 章 | 35 | `ls source/ch*.html` |
| 台账行 | 34 | `data/cases.csv` 行数 |
| 符号格 | 16 | 四轴符号 2⁴（A、N 归一） |
| 落五类 | 13 | `analysis/classify.py` |
| S3 格 | 4 | 其中 S3\* 2 |
| 其余格 | 3 | S0／B1／B2 各 1 |
| 图 | 23 | `grep -c '<figure>' source/*.html` |
| 术语表行 | 110 | `source/back_glossary.html` |
| 索引条 | 85 | 构建日志 `[index]` 或 `output/.indexmap.json` |
| 附录件 | 6 | A—F |
| 案卷例 | 8 | `source/back_failures.html` |
| 案例索引条 | 42 | `source/back_caseindex.html`（台账 34＋案卷 8） |
| 外部实例 | 56 | `docs/CASES-EXT.md`（★20／☆3／○33） |
| 正文汉字 | 238624 | 各章去标签计数 |
| 印刷页 | 506 | `output/book.pdf`（A4） |
| 电子页 | 657 | `output/book-ereader.pdf`（B5） |

**用法**：正文写“三十四行”“十六格”时，与上表同义；写“十四个图”“六十条索引”时同理。**改数先改此表，再跑 `python analysis/numbers.py`**（不一致 exit 1）。
