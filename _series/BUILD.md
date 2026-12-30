# 重建手册（source → 产物）

> 写给三个月后的自己。路径相对 `D:\0_Article`；Python 用系列 venv：
> `PY="/mnt/d/0_Code/Iris Series/.venv/Scripts/python.exe"`（Windows 侧写 `D:\...`，bash 侧写 `/mnt/d/...`）。

## 0 一页流程图

```
书（16 本）  <书>/source/*.html ─┬─ build_book.py --pdf          → output/book.pdf
                                 ├─ build_book.py --ereader --pdf → output/book-ereader.pdf
                                 ├─ build_epub.py                 → output/book.epub（图片位图化）
                                 └─ build_markdown.py             → output/markdown/
                                 → release/（投递包）
合集(1)     合集/build_collection.py → release/00-印刷版.pdf / 01-电子版.pdf / 合集.epub
论文(16)    <篇>/source/paper.md → analysis/assemble.py → generate_publication_suite.py → release.sh
校阅        _series/lint/lint.py → _series/lint/REPORT.md
可视化      make_station / publish_viz（工作台内已含结构图）
```

## 1 构建引擎只有一份

`_series/tools/bookkit/`：

| 文件 | 作用 |
|---|---|
| `book.py` | 组装 HTML、目录（部分→章→节→子节）、章扉页、部分页与小结、页眉/页码、索引、Chrome 打印、PDF 书签 |
| `epub.py` | EPUB 3（nav + ncx）；**SVG 一律先位图化成 PNG** 再打包 |
| `markdown.py` | 单文件与分文件 Markdown；源文件无 `<h2>` 的书补章标题 |

每个仓库只留三样：

- `build_config.py`：本仓的 `FRONT` / `BACK` 清单 + 五个开关（`merge_paragraphs`、`formula_lab`、`flow_tables`、`part_art`、`extra_terms`、`inject_titles`）
- `build_book.py` / `build_epub.py` / `build_markdown.py`：三行薄壳，`from bookkit.xxx import run`
- `source/` `assets/`

**改版式只改 bookkit**；不要在各仓改脚本（`lint` r23 会查副本一致性）。

## 2 一本书的完整走法

```bash
cd <书>
"$PY" analysis/make_figures.py        # 图（有才跑）
"$PY" build_book.py --pdf
"$PY" build_book.py --ereader --pdf
"$PY" build_epub.py
"$PY" build_markdown.py
"$PY" D:/tmp/repack.py "D:/0_Article/<书>" <书>   # 或 scripts/build_release.py（粗码/裂图）
```

- `scripts/build.sh` / `release.sh` 是 CRLF；MSYS bash 会报 `set: pipefail: invalid option`。
  临时用法：`tr -d '\r' < scripts/release.sh > .tmp.sh && bash .tmp.sh && rm .tmp.sh`。
- 页数变了吗：`pypdf` 数 `release/<书>-print.pdf`；章书签数应等于章数且连号。
- EPUB 图齐了吗：`"$PY" _series/tools/epub_audit.py <repo>`（应 0 SVG／0 内联／0 缺引用）。

## 3 EPUB 的图片

- 读者端（Kindle / 多看 / 部分 Kobo / 微信读书）不渲染 `<img src="x.svg">`，2026-12-01 起 EPUB 里全是 PNG。
- **内联 `<svg>` 也不行**：源文件里的 `<svg …>…</svg>` 若原样进 XHTML，HTML 解析器会把 `viewBox` 小写成 `viewbox`、去掉 SVG 命名空间，读者端同样是空白——而且构建不报错。`bookkit/epub.py` 的 `rasterize_inline_svgs()` 会把它换成 PNG（《真空球》的 23 张图走这条）。
- **合集不走 bookkit**：`合集/build_collection.py` 的 `build_epub()` 有自己的图片处理，必须同样走 `_svg_png()`；书仓修好不等于合集修好。
- 位图化链：pymupdf 直接开 SVG（快）；pymupdf 不吃的 SVG（含 `<style>` 选择器的一批）内联进一页 HTML → Chrome 打一页 PDF → pymupdf 出 2 倍图。
- 千万不要用 `<img src="data:...svg">` 或 `file://` 子资源让 Chrome 截图：本机实测都是白页。
- PDF/HTML 仍用 SVG，矢量不受影响。
- **每次重建 EPUB 后跑体检**：`"$PY" _series/tools/epub_audit.py`——应满足 0 个 `.svg`、0 处内联 `<svg>`、0 处缺引用；PNG 头不对或小于 2 KB 也算失败。

## 4 合集

```bash
cd 合集 && "$PY" build_collection.py          # 印刷 + 电子（先量页，再回填）
"$PY" -c "import build_collection as bc, os; bc.build_epub(os.path.join(bc.OUT,'合集.epub'))"
```

- 合集读各卷的 `source/`（不是 release/），附录清单读各卷 `build_config.py` 的 `BACK`。
- 有书改了正文或部分导语，合集必须重出；页数写回 `release/MANIFEST.txt` 与 `_zenodo/registry.json`。

## 5 系列校阅

```bash
"$PY" _series/lint/lint.py            # error 必须为 0
"$PY" _series/tools/epub_audit.py     # EPUB 配图：0 SVG／0 内联／0 缺引用
"$PY" _series/tools/fogcheck.py       # 节长/短节
"$PY" _series/tools/density.py        # 数字密度
"$PY" _series/tools/coherence_audit.py
```

## 6.6 工作台（三合一，交付主入口）

Reader / Explorer / Learn 三张页面已合成一张：`<repo>/assets/<slug>-station.html`。

```bash
"$PY" _series/tools/make_station.py --all      # 32 件 → <repo>/assets/<slug>-station.html
"$PY" _series/tools/publish_viz.py             # 只分发工作台，按中文名投到 工作台/（含图鉴共 33 件）
```

交付目录（一页 + 八个文件夹，**不再有 reader/explorer/learn 三套旧页**）：

```
李毅芃作品集/
  作品总目录.html         （make_catalog.py 生成，38 张卡片）
  工作台/                33 个中文名 html（16 书 + 16 篇 + 图鉴《有限系统的账》1 页）
  专著（10本）/          10 个 PDF（全部 10 本书的印刷版）
  工作论文（15篇）/      15 个 PDF（第 16 篇《隔验》归论外）
  双子卷/                粗码、裂图（印刷版）
  研究纲领（4本）/       真空球、守墓、启封、结算（印刷版）
  论外·连接件/           隔验（PDF；工作台在 工作台/隔验.html）
  合集/                  合集 PDF（2073 页 A4／2490 页 B5）
  单行本/                中道周行集、得鹿梦鱼、风至录、封域记
```

- 同步规则：PDF 一律从各仓 `release/` 的印刷版复制（论文取 `release/00-*.pdf`），合集取 `合集/release/00-合集-印刷版.pdf`；单行本取 `合集/单行本/out/`。文件名＝中文题名＋副题。
- 工作台：`make_station.py --all`（32 件，真空球走 `refresh_station_data.py`）→ `publish_viz.py`（33 件，含图鉴）→ `make_catalog.py`（总目录 38 张卡片）。
- 2026-12-30 实测：工作台 33 页（32 件 + 图鉴 1）、PDF 37 件（专著 10、论文 15、单行本 4、双子卷 2、研究纲领 4、论外 1、合集 1）＋ 总目录 1 页（37 张 PDF 卡 + 图鉴 1 卡 = 38 张卡片）；合集 2073 页 A4／2490 页 B5（重建于六篇论文附录改制之后）。

- 左轨：读（章正文，逐章）｜图（部×章结构图，块宽＝字数，点块跳章）。
- 右轨（可拖宽；窄屏变底部抽屉）：沙盘（式子+滑杆，参数存在 `theory_os_v1_<slug>_params`）／裁决（登记簿，随章过滤）／问（读者自己的 API）。
- 参数反注：正文里的 λ、w、T、c、L、Vol、Cap 可点，右轨对应沙盘会亮；沙盘拉到端点出现“把当前参数带进否证线去问”；“导出”生成 Markdown 质检报告。
- **交付目录只放这一种 HTML**（中文名），旧的 `-reader` / `-explorer` / `-learn` 三种页面不再投放；其生成器（`make_explorers.py`、`inject_formula_lab.py`）已于 2026-12-30 删除，只剩 `make_station.py` 一条路径。

## 7 发布（GitHub / Zenodo）

- 版本 = 真实日期；一个版本一个 tag；同名资产先删再传。
- Zenodo 元数据先写草稿 → 预留 DOI → 回填 `CITATION.cff` / `README` → PUT 内容 → PUT 元数据 → 发布。
- 发布后断言：`rights`/`subjects`/`creators`/`related_identifiers` 非空、`description.count("*")==0`、`version` 等于日期。
- 凭据只在 `~/.zenodo_token` 或 `ZENODO_TOKEN`；仓库里出现过的 token 只能轮换，不能只删。


### 7.1 发新版本的顺序与引用方案（2026-12-02 起）

26 件（registry 在册）＋论外双子卷 2 件的发布顺序（每一步都等前一步落了 DOI 再走）：

1. **六核心**（区分的语言、遗忘的边界、错位的时间、选择的代价、诠释的权衡、涌现的临界）→ 只关联自己的 GitHub 仓库。
2. **四本科普**（只能选两样、心灵的分岔、热点的账单、注意力的主权）→ 关联自己的仓库 + `cites` 六核心的最新 DOI。
3. **十五篇论文** → 关联 `series-workspace` 仓库 + `cites` 六核心的最新 DOI。
4. **合集** → 关联 `series-workspace` 仓库 + `cites` 前 25 件的最新 DOI。
5. **双子卷**（粗码、裂图）→ 关联自己的仓库 + `isPartOf` work 仓库 + `cites` 前 25 件的最新 DOI。

- 引用一律写**最新版本 DOI**（不是概念 DOI），且必须写**完整前缀** `10.5281/zenodo.<id>`。
  **不要写裸数字**（`24739556`）——Zenodo 会把它猜成 PMID/ISSN（显示成 `2474-0187 (ISSN)`），
  这是 2026-12-02 第一次写关系时踩过的坑。`zenodo_meta_fix.py` 发布后会回读校验，坏条目自动重写。
- 四册单行本（中道周行集／得鹿梦鱼／风至录／封域记）**不单独建记录**，只作为合集包的四个独立 PDF 附上。

```bash
"$PY" _series/tools/zenodo_publish.py --dry --group A,B,C,D,E   # 只看计划
"$PY" _series/tools/zenodo_publish.py --group A --publish       # 逐组发布
"$PY" _series/tools/zenodo_publish.py --fix-meta                # 本地元信息（notes/版本）
"$PY" _series/tools/zenodo_meta_fix.py                          # 线上：重写 related_identifiers（不换版本）
```
## 论文 release 的图件

**release/ 不放图件副本**（2026-12-11 起）：图件唯一来源是各仓 `assets/figures/`；发布 HTML 已 base64 内联，PDF 自带矢量/位图。各仓 `release.sh` 里原来的 `cp ... fig*.png` 行已删；清理掉的 143 张副本（21.0 MB）记在 `_series/review/DELETIONS.md`。

## 图谱（有限系统的账 / 内名 一炉图）

单文件百科式长页面，外形照工作台（顶栏「读／图／练」分段、左轨目录、右抽屉三格：速查／术语／自测）。

- 名字：**有限系统的账**（备选：有限系统论；内名：一炉图）。与合集《有限系统的取舍》成对。
- 唯一源：`_series/atlas/src/*.md`（正文）与 `_series/atlas/atlas.json`（表与十四道判断题）。
- 生成：`"$PY" _series/tools/make_atlas.py` → `合集/atlas/atlas.html`（内联 CSS 与 JS，无外链）。
- 校验：`"$PY" _series/tools/make_atlas.py --check`（禁词、件数、外链、锚点、字段、限度引用）。
- 交互：生长链步进器、v*/k* 小模型、阈值立方（3D）、十四道判断题即时判、术语悬浮提示、已读进度。
- 纪律：改内容改源，不改 HTML；不写件数；每个判断带等级；四把尺只判决，不进派生链。