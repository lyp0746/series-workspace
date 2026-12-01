# 重建手册（source → 产物）

> 写给三个月后的自己。路径相对 `D:\0_Article`；Python 用系列 venv：
> `PY="/mnt/d/0_Code/Iris Series/.venv/Scripts/python.exe"`（Windows 侧写 `D:\...`，bash 侧写 `/mnt/d/...`）。

## 0 一页流程图

```
书（11 本）  <书>/source/*.html ─┬─ build_book.py --pdf          → output/book.pdf
                                 ├─ build_book.py --ereader --pdf → output/book-ereader.pdf
                                 ├─ build_epub.py                 → output/book.epub（图片位图化）
                                 └─ build_markdown.py             → output/markdown/
                                 → release/（投递包）
合集(1)     合集/build_collection.py → release/00-印刷版.pdf / 01-电子版.pdf / 合集.epub
论文(15)    <篇>/source/paper.md → analysis/assemble.py → generate_publication_suite.py → release.sh
校阅        _series/lint/lint.py → _series/lint/REPORT.md
可视化      make_atlas / make_reader / make_index / publish_viz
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

## 3 EPUB 的图片

- 读者端（Kindle / 多看 / 部分 Kobo / 微信读书）不渲染 `<img src="x.svg">`，2026-12-01 起 EPUB 里全是 PNG。
- 位图化链：pymupdf 直接开 SVG（快）；pymupdf 不吃的 SVG（含 `<style>` 选择器的一批）内联进一页 HTML → Chrome 打一页 PDF → pymupdf 出 2 倍图。
- 千万不要用 `<img src="data:...svg">` 或 `file://` 子资源让 Chrome 截图：本机实测都是白页。
- PDF/HTML 仍用 SVG，矢量不受影响。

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
"$PY" _series/tools/fogcheck.py       # 节长/短节
"$PY" _series/tools/density.py        # 数字密度
"$PY" _series/tools/coherence_audit.py
```

## 6 可视化与索引

```bash
"$PY" _series/tools/make_atlas.py <书>
"$PY" _series/tools/make_reader.py <书>
"$PY" _series/tools/make_index.py
"$PY" _series/tools/publish_viz.py    # 一源三投 + 哈希对账
```

重建阅读页/地图后必须重跑 `publish_viz.py` 与 `make_index.py`，否则 `MANIFEST.txt` 与实物对不上。


## 6.5 学习台（读 / 算 / 卡 / 裁决 / 问）

```bash
"$PY" _series/tools/make_learn.py --all      # 产出 <repo>/assets/<slug>-learn.html
# 分发：assets → interactive → 可视化阅读台（+ index.html 的“学习台”按钮）
```

- 数据全部来自本仓 `source/`：章正文、场景引文、带走句、判据框、附录登记簿（按表头找“推翻/作废”列）。
- 演算沙盘在 `_series/tools/learn_labs.py`：**只搬书里已有的式子**（v*、k=2√c、L=Vol/Cap、t*=2c/v²、R=λn/λ2、贝叶斯赔率…）；没有式子的书给判定型沙盘。
- AI 面板不经过任何服务器：读者填 Base URL + Key + 模型名，浏览器直连；Key 只进 localStorage。另有“复制上下文”给没有 Key 的读者。
- 改完必须重跑分发，否则阅读台里的学习台是旧版。


## 6.6 工作台（三合一，交付主入口）

Reader / Explorer / Learn 三张页面已合成一张：`<repo>/assets/<slug>-station.html`。

```bash
"$PY" _series/tools/make_station.py --all      # 26 件
"$PY" D:/tmp/organize.py                       # 分发：中文名 + 分文件夹 + 作品总目录.html
```

- 左轨：读（章正文，逐章）｜图（部×章结构图，块宽＝字数，点块跳章）。
- 右轨（可拖宽；窄屏变底部抽屉）：沙盘（式子+滑杆，参数存在 `theory_os_v1_<slug>_params`）／裁决（登记簿，随章过滤）／问（读者自己的 API）。
- 参数反注：正文里的 λ、w、T、c、L、Vol、Cap 可点，右轨对应沙盘会亮；沙盘拉到端点出现“把当前参数带进否证线去问”；“导出”生成 Markdown 质检报告。
- **交付目录只放这一种 HTML**（中文名），旧的 `-reader` / `-explorer` / `-learn` 三种页面不再投放；仓库里保留生成器，但不再分发。

## 7 发布（GitHub / Zenodo）

- 版本 = 真实日期；一个版本一个 tag；同名资产先删再传。
- Zenodo 元数据先写草稿 → 预留 DOI → 回填 `CITATION.cff` / `README` → PUT 内容 → PUT 元数据 → 发布。
- 发布后断言：`rights`/`subjects`/`creators`/`related_identifiers` 非空、`description.count("*")==0`、`version` 等于日期。
- 凭据只在 `~/.zenodo_token` 或 `ZENODO_TOKEN`；仓库里出现过的 token 只能轮换，不能只删。
