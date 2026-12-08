# 新会话启动（复制这段）

```
新会话启动：真空球（研究纲领）续写

工作区：D:\0_Article；产物：constraint-collapse/（不发布、不碰 DOI、不入合集）。
身份：李葳蕤（沿用，不必重新介绍）。

先读（按顺序）：
1. constraint-collapse/docs/STRUCTURE.md        # 七部分约 35 章；章号=阅读序；每部分有枢纽章
2. constraint-collapse/docs/CHAPTER-KIT.md      # 章法 v3：十二块、密度、再浓缩条款、粗码糟粕清单
3. constraint-collapse/source/README.md         # 章序与重排规则
4. constraint-collapse/docs/THEORY.md（重点 §2.3 七区、§4.36—§4.54、§5 动力学）
5. constraint-collapse/docs/PROTOCOL.md / ZONES.md / EXTCODE.md / COVERAGE.md
6. constraint-collapse/analysis/README.md       # tree_check.py（exit 0 为准）

已完成：正文 35 章（一 3、二 6、三 6、四 5、五 5、六 6、七 4），章号连续 1—35；七部分、前置 5 件、后置 6 篇、附录 A—F 六件。
现状（2026-12-08.1，已发布 GitHub；未申请 DOI、不入合集）：
- 字数：正文 237,484 汉字；章均 6,300—7,000。
- 台账：`data/cases.csv` 34 行（另加 `人物账` 列作指针）；核对器一致 32／不入区 1／层图 1，exit 0。
- 装置：图 23（含前置图版一／二）；术语表 110 行（记号／领域／外来）；索引 85 条；案例索引 42 条；失败学案卷 8 例；七处“本部分让出了什么”；35 章人物账。
- 产物：`output/book.pdf`（505 页 A4）、`book-ereader.pdf`（657 页 B5）、`book.epub`、`book.html`、`markdown/`；`release/` 投递包（ASCII 资产名，MANIFEST 与实物一致）。
- 工作台：`assets/constraint-collapse-station.html`（48KB、单文件、零外链）；系列同壳、真 4D、折叠与轨迹、案例叠加、移动端手势、打印回退图 9.3；十六格与 `classify.py` 逐格一致。
- 验证口径：lint 0 error／0 warn；classify／tree_check／xref／numbers 全 exit 0；正文 11.8pt 未被整册缩放；PDF 越界 0；EPUB XML 无错。

未做（已知缺口，不藏）：
1. 没有第二编码者；九问没有隔周重测；`phase_model.py` 未入库。
2. `docs/CASES-EXT.md` 56 行，34 行待补（第三、五部分优先），已冻结。
3. 台账是横截面：只有 npm 一条全序列；口径变更史一列未建。
4. w 的三分量没有量化；M 的造尺只做过概念描述。

发布流程（已执行一次，留档）：`bash scripts/release.sh` → GitHub release `2026-12-08.1` → 资产 ASCII 名（中文名会被 GitHub 规范化成 `default.html`，所以不传中文名）→ `_series/tools/publish_viz.py` 投工作台到 `release/` 与作品集目录。

以下是做书清单（已执行，留作记录）——
1. 前置：`front_preface.html`（≤4,000 字）、数据与时间线声明（2026 快照、原始快照位置）、`front_*.html` 其余（导言、读法）。
2. 附录 A—F（每份 ≤1,200 字，按骨架 A 形式化／B 数据与复现／C 协议与稳健性／D 可证伪登记簿／E 工具与清单／F 证据与数据缺口）。
3. 书脊件：`book.json` 定稿（副题、摘要、关键词）、封面（B5 单设）、目录与部位页。
4. 构建：`python build_book.py --pdf` → `--ereader --pdf` → `build_epub.py` → `build_markdown.py` → `bash scripts/validate.sh` → `bash scripts/release.sh`。
5. 发布前：跑 `_series/review/SELF-CHECK.md`；确认资产名 ASCII、MANIFEST 与实物一致；不申请 DOI、不进合集（本纲领的既定边界）。

接手包（第七部分 35 章列的六项，按成本排）：①台账加“口径变更史”列；②九问编码一人隔周重测；③第二编码者重编六行；④三条公开序列（床位／鳕鱼／珊瑚）；⑤`phase_model.py` 入库；⑥术语表＋反向索引。
先做哪三件：口径变更史 → 三条序列 → 换人重编（互为条件，不能倒序）。

写法（硬规矩）：
- 每章十二块：题记(.epi)、主提问框、路线图(.route)、场景(≤1,200 字)、记号框(.define ≤3 新符号)、机制、案例表、反例、可查的样子(.box case)、干预、人文关怀、三阶表、浓缩表、五句式小结+带走+钩子、章末文献(.refs)。
- 每章恰好一条展示式（MathML + <span class="num">(N.1)</span>），并写“它从哪来／它不管什么”。
- 浓缩表必写：旧作品给了什么、与本章哪里冲突、怎么处理。冲突不许静默合并。
- 不称“第三领域”、不称“同调”、不写宣言、不追 A；方向可干预，幅度不写。
- 不设字数上限；低于底线先查块与浓缩，不查词；“这不是…是…”每章 ≤3 次。

命令：
python _series/lint/lint.py --item constraint-collapse      # 章节级必须 0 项（r08 部分章数不足可留）
python analysis/tree_check.py                               # 必须 exit 0
```

## 交接备注（给下一次的自己）

- 第 4 章《分层记账》是第二部分的开门章（量轴前先定观测层），不是第四部分。
- 第三部分两处“改过”的痕迹要保留在正文：A 与 N 由“嵌套”改“独立”（印尼 A=1、N=0）；维度开关拆成 L 与 G。
- 七区不是格：M=1 与其他区不可比，B1/B2 是窟窿；第四部分已写成代数语言（第 18 章：带优先级的不交并；B2 在准入闸下可证为空）。
- 台账里“推演（C）”三行（大模型基准、模型权重、稳定币）不作证据；S2 是“约定区”，成立标准与动力学区不同。
- 已知未做：层图（L=1）只有判据核对、无层间估算；M 的“造尺”只做过概念描述；任何案例都没有三分量 w 的量化。
- 第四部分新增的缺口（下一部分别忘）：①`phase_model.py` 未入库，相图与三条负结果均不可复跑（等级封顶 C）；②同族的机制置换实验没做；③核对器没有第二个实现、没有第二编码者；④“轨迹数据”完全没有——34 行是横截面。
- 第四部分的枢纽章是第 19 章（合看＋自检），交接落在第 20 章末；第五部分的枢纽是第 25 章（合看＋交接＋自检，三职齐）。
- 第六部分新增的缺口（写第七部分时别忘）：①五个前沿领域的读数据都在别人手里；②注意力与诊断的收益不可计价；③没有跨领域九问编码（同一人隔周重测也没做）；④链主与平台的两层数据没有；⑤稳定币流动性没有压力测试；⑥“第二编码者”已连续三部分被记为未做。
- 第五部分新增的缺口（写第六、七部分时别忘）：①四章判据都要“两期同口径”，台账一行都没有（只有 npm 全序列）；②“口径变更史”一列没建；③开维的层间选择强度没估；④锁死的 C 未量化；⑤第二编码者从第四部分拖到现在仍未做。
- 第五部分三条判据可直接复用：跳跃=同层余量翻号且区变；漂移=区不变而余量单调缩；解除=Δπ>C 且 s≤s*。三式都写在正文里，抄用时连口径与阈值一起抄。
- 修订纪律照旧：改树要一次改三处（表、树、措辞），门槛是“第二个同类案例”；被自己否掉的猜想（λ₂ 序参量、算子非对易、拆补撤销）留在文档里，不顺手改掉。
- 旧章缺展示式：第 1、3、4、9、15 章为 0 条（16—20 各一条，合规矩）。要补就一次补齐并统一编号，别在增量里补。

## 第五轮（待执行）：工作台照粗码壳重写；可选方法论注记；Zenodo 发布

1. 工作台：以 `resolution-grain/assets/resolution-grain-station.html` 为底稿（不要自造壳）。
   删：其 39 章数据、其文案、AI/问答块。
   留：七页签（读/图/检查台/沙盘/裁决/问/导出）、localStorage 预置/保存/清除、打印回退。
   换：DATA（chapters 35／zones 9／cases 34／tools 4／nine 9）、三图（16 格超立方／相图地形／谱系树）、四道校次面板、w 三角。
   验收：七页各有字、页内汉字 ≥8,000、16 格与 classify.py 一致、断网可用、打印回退 3 页、≤400KB。
2. 可选（默认采纳）：ch18 末尾加半页「方法论注记（C）」——只写三句：本书只做边界（准入闸、失败线、代价归属），不做内部拟合；这是方法选择，不是定理；要形式化先给出 ω 的定义，本书没有做。不加公式、不写 Stokes/Langlands 之名。
3. Zenodo（token: ~/.zenodo_token）：建草稿→预留 DOI→写 CITATION/README→上传 GitHub release 同套 16 件→commit→PUT 元数据→publish。
   元数据：publication/book；CC-BY-4.0；languages zho,eng；publisher 独立出版；version 2026-12-08；subjects/keywords 中英；related_identifiers isSupplementTo=GitHub repo；标题含 " / " 且 >60 字符；描述十段中文＋英文；断言 description.count("*")==0。
4. 收尾：把 DOI 写回 CITATION.cff／README／GitHub release 说明；文集 PDF 与总目录页数（506）核对。
