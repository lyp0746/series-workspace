# 修订说明（本版）

- **日期／版本**：2026-12-08.1（同日续修；正文与前版同一天完成，版本号加 `.1` 区分）
- **状态**：已发布（GitHub）；未申请 DOI、不进合集。系列之外的研究纲领。
- **资产名**：一律 ASCII（`constraint-collapse-*`）；旧的中文名资产先删后传，见下。

## 本版做了什么

1. **内容提要改三段式**（做什么／四层得到什么／不做什么），556 字（含标点），关键词 15→25；`CITATION.cff` 与 `README` 同步。引擎支持空行分段，提要不再挤成一块。
2. **35 章各加一段“人物账”**：人＋年份＋机构＋一笔账＋谁付账＋落点＋等级；段末带“可查与失败线”“对照”“落在表上”。优先第二、三部分；约 1.4 万汉字。台账 `cases.csv` 加 `人物账` 列作指针（行数仍 34）。
3. **前置加两件**：表 3.1／3.2 人物与案例速查（35 人＋34 行）、表 4.1 时间线（1660—2022，只收已入账年份）。前置由 3 件变 5 件。
4. **七处“本部分让出了什么”**：一句代价＋一句“这条限制使…成为可能”，与第 25 章谱系呼应。
5. **术语表 67→110 行**，加“类”列（记号／领域／外来）；索引 60→85。新增 σ*、θ*、κ*、预序、半格、迟滞、路径依赖、AQL、LTPD、FRAND、ICER、MRV 等。
6. **图 21→23**：图版一（四轴相图地形）、图版二（失败线矩阵），各占一页。
7. **工作台重写**：对齐系列外壳（顶栏 54px、`--ink/--alt`、无衬线、三栏全屏、overflow hidden）；六个旋转平面的真 4D、开关折叠动画、缩放平移、参数轨迹、案例叠加、移动端手势；JS 树逐行移植 `classify.py`，页内自检十六格；打印回退为图 9.3 静帧。

## 本版没做什么

- 没有新增附录（A—F 六件已满）；没有改章号、节号、附录字母。
- 没有第二编码者；没有九问重测；`phase_model.py` 仍未入库。
- 不称“第三领域”、不称“同调”、不写宣言；不把方向写成幅度。

## 改动留痕

- 新增内容一律不占节号：人物账用 `.box-person`，部分让出用 `.box-yield`；前者插在“本章小结”之前，后者插在枢纽章“本章小结”之前。
- 图版宽 150mm（版心宽）。试过 170mm 出血，会触发 Chrome 整册缩放（正文 11.8pt→11.1pt，页数 505→475），已回退。
- 页数：505 页 A4／657 页 B5；正文汉字 237,484（+14,847）；台账 34 行；图 23；术语 110；索引 85。

## 四道校次（本版实测）

```bash
python _series/lint/lint.py --item constraint-collapse   # 0 error / 0 warn
python analysis/classify.py                              # 16 格逐格一致，exit 0
python analysis/tree_check.py                            # 一致 32／不入区 1／层图 1，exit 0
python analysis/xref.py && python analysis/numbers.py    # 未引用 0／区号不符 0；数字总表一致
```

## 资产清单（ASCII）

| 资产 | 内容 |
|---|---|
| `constraint-collapse-print.pdf` | 印刷版 A4，505 页 |
| `constraint-collapse-ereader.pdf` | 电子阅读版 B5，653 页 |
| `constraint-collapse.epub` | EPUB 3 |
| `constraint-collapse.html` | 单文件网页版 |
| `constraint-collapse-ereader.html` | 电子阅读版 HTML |
| `constraint-collapse.md` | 合并 Markdown |
| `constraint-collapse-markdown.zip` | 分文件 Markdown |
| `constraint-collapse-station.html` | 工作台（单文件、断网可用） |
| `constraint-collapse-cover.svg` | 封面矢量 |
| `README.md` / `RELEASE-NOTES.md` / `DATA-GAPS.md` / `CONTRIBUTING-DATA.md` | 说明与缺口 |

## About（中英双语，供仓库设置）

> 把理想一条条抽掉，看真实世界先塌在哪里：四轴、四开关与七区的反向分类。35 章、34 行台账、可跑的核对器；只给方向，不给幅度。
>
> Ablating the idealizations one by one: reverse classification into four axes, four switches and seven zones. 35 chapters, a 34-row ledger, a runnable checker — directions only, no magnitudes.
