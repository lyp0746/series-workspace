# 公式规范（全系列）

> 范围：十本书、十五篇论文、双子卷（粗码／裂图）、四本研究纲领，以及此后新增的件。
> 执法：`_series/lint/lint.py` 的 **r29**（展示式必须是 MathML；正文展示式必须有编号）。
> 与 skill 的关系：`academic-book-pipeline/SKILL.md` 的 **Formulas** 段是本规范的摘要；冲突时以本文件为准。

---

## 1 展示式

正文中的展示式一律写成：

```html
<div class="eq"><span class="body"><math display="block">…</math></span><span class="num">(N.k)</span></div>
```

- **必须用 MathML**，不许用 `<pre>`、纯文本、图片代替展示式。
- **正文（`ch*.html`）必须带编号** `(N.k)`，按章连续，一章一套，不重号。
- **前置页与附录不编号**：`front_*.html`、`appendix_*.html` 里的展示式只放 MathML，不放 `<span class="num">`。理由：附录小节号也是 `A.1` 形态，若式号也用 `A.1`，两个命名空间会撞。
- 编号右对齐（沿用中文书版式；不采用 Axler 的左边缘式号，避免全套重排）。

## 2 写法细则

| 项 | 规则 | 例 |
|---|---|---|
| 变量 | 斜体 `<mi>`；同一符号全书同形 | `<mi>λ</mi>` |
| 算子 | 正体：`<mi mathvariant="normal">cos</mi>` 或 `<mo>log</mo>` | `<mi mathvariant="normal">vol</mi>` |
| 上下标 | `<msub>/<msup>`；不写 Unicode `²³⁻₀` | `<msup><mi>n</mi><mn>2</mn></msup>` |
| 分式 | 展示式用 `<mfrac>`；行内可用 `a/b` | `<mfrac><mn>1</mn><mn>2</mn></mfrac>` |
| 文本 | `<mtext>` | `<mtext>当 </mtext>` |
| 关系符 | `<mo>`；`<` 写成 `&lt;` | `<mo>≤</mo>` `<mo>&lt;</mo>` |
| 空白 | `<mspace width="1em"/>`；不用全角空格排版 | — |

## 3 行内数学

- 行内变量用**一种**标记，不许同书混用：
  - `.s`（`<span class="s">λ</span>`）：distinction、impossibility；
  - `<i>`（`<i>λ</i>`）：resolution、capacity；
  - 其余书若行内变量极少，可保持纯文本，但同一符号至少在同节内一致。
- 行内不追求 MathML；MathML 只用于展示式。理由：行内 MathML 会破坏断行与中文基线。

## 4 转换顺序

1. 先把纯文本展示式转 MathML；
2. 再把 Unicode 上下标改成 `<msup>/<msub>`；
3. 再把 `s.t.`、`当`、`其中` 等改成 `<mtext>`；
4. 最后补编号；编号只在正文补。

## 5 禁止

- `<pre>` 公式块；
- 纯文本展示式（r29 error）；
- 正文展示式无编号（r29 warn）；
- 同书内同一符号两套标记（人工复核，lint 暂不抓）；
- 附录式号与附录小节号同形（`A.1` 式 + `A.1` 节）。

## 6 现状（2026-12-06）

| 书 | 展示式 | MathML | 正文编号 | 备注 |
|---|---:|---:|---:|---|
| distinction-evolution | 24 | 24 | 24 | 合规 |
| impossibility-triangle | 28 | 28 | 17 | 附录/前置 11 个不编号，合规 |
| resolution-grain | 88 | 88 | 88 | 合规 |
| entropy-spiral | 42 | 42 | 42 | 合规 |
| capacity-cascade | 44 | 44 | 44 | 合规 |
| 其余 21 件 | 0 | 0 | 0 | 无展示式；行内统计量不适用 |

论文（`source/paper.md`）没有 LaTeX 公式；`$` 出现处均为金额，不是数学。
