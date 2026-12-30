# series-workspace · 有限系统的取舍（工作区）

**同一作者的独立研究系列：十本书 ＋ 十五篇工作论文 ＋ 一部合集 ＋ 双子卷《粗码》《裂图》＋ 四册单行本。**
A single-author research series: ten books, fifteen working papers, one collection, two twin volumes, four chapbooks.

> **件数与 DOI 只有一个来源：`_zenodo/registry.json`。**（`inventory.tsv` 已退役。）
> **交付目录**：`C:\Users\16103\Downloads\李毅芃作品集\`——每件一份 PDF，加 `工作台\`（32 件＋图鉴，共 33 页）与 `作品总目录.html`（38 张卡片）。

## 这是什么 ｜ What this is

| 类 | 件 | 位置 |
|---|---|---|
| 书（学术 6 ＋ 通俗 2 ＋ 科普 2） | 10 | 各自独立仓库（见下） |
| 工作论文 | 15 | 本仓各目录（`source/paper.md` 为唯一来源） |
| 合集《有限系统的取舍》 | 1 | `合集/`（印刷版 2073 页 ／ 电子版 2490 页 ／ EPUB） |
| 双子卷（不进合集、不进 registry） | 2 | `resolution-grain/`（粗码，786 页）、`graph-fracture/`（裂图，679 页） |
| 单行本 | 4 | `合集/单行本/`：中道周行集（9 页）、得鹿梦鱼（27 页）、风至录（26 页，A5）、封域记 |
| 规范、校阅、工具 | — | `_series/`（`spec/` `lint/` `tools/` `review/` `BUILD.md`） |

## 32 件的工作台 ｜ Workstations (32)

每件一个 `assets/<件>-station.html`（三合一；分发含图鉴共 33 页）：左轨**读**（章正文）／**图**（部×章结构图）；右轨可拖宽的检查台——**沙盘**（式子搬上滑杆）、**裁决**（可证伪登记簿）、**问**（AI 解读）。参数反注与“带去质询”已接好。
AI 走读者自己的接口（Base URL ＋ Key ＋ 模型名，OpenAI 兼容），Key 只存本机；没有 Key 也能“复制上下文”。

**全部离线单文件、断网可开、零服务器。**


## 命令 ｜ Commands

```bash
PY="/mnt/d/0_Code/Iris Series/.venv/Scripts/python.exe"
"$PY" _series/lint/lint.py                    # 全校阅 32 件（error 必须为 0）
"$PY" _series/tools/make_station.py --all     # 32 个工作台
"$PY" _series/tools/publish_viz.py            # 分发工作台（中文名，33 页）→ 交付目录
"$PY" _series/tools/make_catalog.py           # 作品总目录.html（38 张卡片）
```

构建与发布的全流程见 **`_series/BUILD.md`**（引擎只有一份：`_series/tools/bookkit/`）。

## 纪律 ｜ Discipline

结论强度 ≤ 证据强度（A 官方可复现／B 稳定公开估计／C 稀疏·构造·思辨）；禁词：必然、注定、不可避免、无法消除、死路；
可证伪登记簿 append-only；已发布的 DOI 与资产名不改名、不覆盖，修订只发新版本。详见 `AGENTS.md`。

## 许可 ｜ License

正文 CC BY 4.0；脚本 MIT。
