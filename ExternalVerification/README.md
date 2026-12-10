# 隔验：粗码与裂图之间的那一层

**验证的分离、协议层垄断与三个判例**

*Separated Verification: The Layer Between Coarse Codes and Fractures*

---

**DOI**：[10.5281/zenodo.25059714](https://doi.org/10.5281/zenodo.25059714)（概念 DOI [10.5281/zenodo.25059713](https://doi.org/10.5281/zenodo.25059713)）

## 这是什么

**论外·连接件**（一篇论文，不是书）。**不建独立仓**：留在 `series-workspace` 总仓的 `ExternalVerification/` 下。不入合集、不进九书十五篇的计数；**已于 2026-12-10 发 Zenodo**（DOI 见上），但**不占系列席位**——与《粗码》《裂图》《真空球》同为论外，registry 中不登记。

它的位置只有一句：**粗码算压缩的价，裂图算接缝的价；本文问第三个价——验证的价。**

- 与《粗码》（`resolution-grain`）：只引 **第 18 章**（谱隙与上界族）与 **第 39 章**（九处空白与"十倍数据"判据），不改它的公设。
- 与《裂图》（`graph-fracture`）：只引 **第 38 章**（会师与三形态）与 **第 39 章**（在哪里停），不改它的账。
- 与《真空球》（`constraint-collapse`）：只借"抽掉一条理想化"的方法，不改它的四轴、不加第五轴、不重画七区。

**引用纪律：只写章号，不写节号。** 两本姊妹卷在 2026-12-10 动过节号（18.10／38.10 空号回填），节号会漂；本文一律写"第 N 章"。

## 状态

| 项 | 值 |
|---|---|
| 版本 | **4.4（2026-12-10，已发布）** |
| 体例 | 论文：15 节，一条结果一节；附录 A—F；无部分、无章 |
| 篇幅 | 正文 **43,247 汉字**；印刷 **117 页**（A4）；**18 图 / 21 表** |
| 数据 | `data/cases.csv` 60 例（判断）＋`data/cases_external.csv` 60 例（文献转译）＋六轮盲档 v1—v8 与三家回信（`data/coder2_raw/`） |
| 结论 | **四档作废、组织分离退回描述、只保留分布分离**（六轮实测：org 12／0／2，dist 8—9/12） |
| 图 | 17（只进 `assets/figures/`；`analysis/make_figures.py` 一次重画）|
| 证据 | 判例一 C（构造）＋B（材料分布）；判例二 C（单次观察，带快照日）；判例三 B（公开论文与公开评测） |
| 一致率 | 两套 60 例 60/60（同源，不是信度）；主判据＝规则复现／分离效度／反例仍在 |

## 目录契约（论文体例，不是书）

```
source/paper.md                 唯一正文来源
assets/figures/*.png            图件只在这里
data/schema.md, cases.csv       60 例编码表：列定义 + 逐行数据
analysis/assemble.py            表与图注入 → 根目录合并稿
analysis/audit.py               节数／否证线／禁词／节号引用／声明 五查
generate_publication_suite.py   Markdown → HTML → A4 PDF（通用模板，勿改）
versions/CHANGELOG.md           内部记录，不进发布包
上传前检查清单.md                发之前逐条打勾
隔验_….md / .html / .pdf  产物在仓库根
release.sh                      打包到 release/（先构建再打包）
```

## 怎么跑

```bash
PY="D:/0_Code/Iris Series/.venv/Scripts/python.exe"

"$PY" analysis/make_figures.py      # 17 张图（从 cases.csv 与手写小表现算）
"$PY" analysis/assemble.py          # data/table_*.md + 图 → 根目录合并稿
"$PY" analysis/audit.py             # 五查；有 error 退出码 1
"$PY" analysis/crosscheck.py        # 两套 60 例的一致率与 κ
"$PY" generate_publication_suite.py # .md → .html → .pdf
bash release.sh                     # release/：主文件 + 图件 + MANIFEST
```

## 不做什么

- 不做中古史断案：门阀在三国成不成立，不是本文的题目；本文只问"这场争论为什么一百年不收敛"。
- 不给年份、不给幅度：判例只报位置与已发生的读数。
- 不评价三种介质哪个对：本文只用一个变量（Γ），其余当背景。
- 不进合集、不进 registry、不发 Zenodo。若日后要发，先改身份，再谈 DOI。
