# 分析脚本

## 已有

- `tree_check.py`：把 `data/cases.csv` 逐行跑两棵判定树，与台账“区”列比对。
  - `T_PROTOCOL`：严格照 `PROTOCOL.md` §3 的八步（不看 ρ，不设准入闸）。
  - `T_DEF`：照 `THEORY.md` §2.3 的表（ρ>1 才进 S4；反身无慢变量 → S3）。
  - 统一套 `PROTOCOL.md` §2：阈值未声明 → 区记“不可判”。
  - 用法：`python analysis/tree_check.py`（`--json` 输出结构）。退出码 0=全一致，1=有需处置，2=读不到数据。
  - 它只报不改：改树要一次改三处并跑回归（见 `THEORY.md` §4.44）。

  2026-12-07 首跑：一致 5／台账超前（阈值未声明）3／台账与两树都不一致 5／定义缺口 1／不入区 1。

- `cod_recovery.py`：鳕鱼恢复的两点算术（1%→10%，倍增 5.8 年，回半约 14 年）。明确的界线：**算术，不是预测**；恒速外推已被“生活史恢复 84 年”的估计部分否证，这正是它不能当预报用的理由。

- `make_station.py`：生成 `assets/constraint-collapse-station.html`（单文件、断网可用）。模板 `station_template.html` 照《粗码》同壳；数据构建时注入：35 章原文、7 部分、9 区、34 行台账、3 行谱系。用法：`python analysis/make_station.py`。

- `npm_base.py`：left-pad 事件的基座读数。抓 npm 下载量（18 个月窗口拼接），算事件前后变化、替代品 `pad-left` 的份额、保留比。缓存 `data/npm_daily.csv`（4351 天）。**口径**：绝对下载量＝生态规模×依赖数，不可用于判锁定；只报份额。

## 待建

- `phase_model.py`：二码／三码／图模型的复制子＋反身＋慢变量。
- `phase_sweep.py`：β×ρ、β×ε、β×A 扫描（现有 `assets/figures/*.png`、`*.npy` 由临时命令生成，**未入库**）。
- `homotopy.py`：λ:1→0 的塌陷路径。
- `split_merge.py`：拆／补两种顺序的 λ₂ 比较。

产出只写 `assets/figures/`；不建 `_temp/`。图与脚本同源：没有脚本的图，按“不可复算”处理，等级封顶 C。
