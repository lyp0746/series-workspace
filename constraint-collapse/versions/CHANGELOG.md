# CHANGELOG（内部记录，不进发布包）

## 2026-12-07（二）　标准书仓搭起；章目保持未定

- 补齐标准书仓：`build_config.py`、`build_book.py`／`build_epub.py`／`build_markdown.py`（薄壳）、`scripts/{build,validate,release}.sh`、`assets/css/`、`source/README.md`、`interactive/`、`assets/svg/`。
- `parts.json` 只留 5 个部分占位，`chapters` 为空；**章目、章数、部分划分都不锁**，正文按“一个机制一章”生长后再编号。
- `book.json` 元数据已建；FRONT/BACK 暂空。

## 2026-12-07　立项：研究纲领，体裁与目录定稿

- 从 `_series/review/` 迁入四份文档：`docs/THEORY.md`、`PROTOCOL.md`、`HELDOUT.md`、`INTERVENTIONS.md`；图件迁入 `assets/figures/`。
- 体裁定为**研究纲领**：5 部分 17 章，每章六段；豁免专著 22—28 章骨架；默认 C 级，不追 A。
- `source/book.json`、`source/parts.json` 已建（5 部分 17 章）；`source/ch*.html` 待写。
- 边界写死：只覆盖共享状态的塌陷；方向可干预，幅度不写。
