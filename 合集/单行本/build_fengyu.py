# -*- coding: utf-8 -*-
"""《封域记》单行本：拉卡托斯式对诘与边界案卷（A5）。

版式与《风至录》同一套字与色，但声音分三层：
  1. 应者（P）＝正常正文；
  2. 诘者（Q）＝左侧细线＋朱砂小菱形，字压灰，像另一个人在追问；
  3. 案卷（N）＝篇末小字，编号与正文 [^n] 对应。

用法：
    "$PY" build_fengyu.py
    "$PY" build_fengyu.py --out 某路径.pdf
"""
import io
import os
import re
import sys

from reportlab.lib import colors
from reportlab.lib.units import mm
from reportlab.lib.enums import TA_LEFT, TA_CENTER
from reportlab.lib.styles import ParagraphStyle
from reportlab.platypus import (SimpleDocTemplate, Paragraph, Spacer, PageBreak,
                                KeepTogether, Table, TableStyle)

import common as C

HERE = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.join(HERE, "封域记.md")
OUT = os.path.join(HERE, "out", "封域记：剪枝算子、反例吞吐与两座不可干预之界.pdf")

# —— A5：与《风至录》同开本 ——
C.PAGE_WIDTH, C.PAGE_HEIGHT = 148 * mm, 210 * mm
C.MARGIN_L, C.MARGIN_R = 19 * mm, 17 * mm
C.MARGIN_T, C.MARGIN_B = 20 * mm, 18 * mm

CINNABAR = getattr(C, "CINNABAR", colors.HexColor("#9E2B25"))
HAIR = colors.HexColor("#D9D2C2")


def esc(t):
    t = t.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")
    return re.sub(r"\[\^(\d+)\]", r"<super>\1</super>", t)


def parse(path):
    meta = {"title": "", "sub": "", "by": "李毅芃", "seal": ""}
    sections, notes = [], {}
    cur = None
    for raw in io.open(path, encoding="utf-8").read().split("\n"):
        line = raw.rstrip()
        if not line.strip():
            continue
        if line.startswith("# "):
            meta["title"] = line[2:].strip(); continue
        if line.startswith("SUB "):
            meta["sub"] = line[4:].strip(); continue
        if line.startswith("BY "):
            meta["by"] = line[3:].strip(); continue
        if line.startswith("SEAL "):
            meta["seal"] = line[5:].strip(); continue
        if line.startswith("## "):
            head = line[3:].strip()
            cur = {"head": head, "blocks": []}
            sections.append(cur); continue
        if line.startswith("### "):
            if cur is not None:
                cur["blocks"].append(("H3", line[4:].strip()))
            continue
        m = re.match(r"^N(\d+)\s+(.*)$", line)
        if m:
            notes[int(m.group(1))] = m.group(2)
            continue
        if cur is None:
            continue
        if line.startswith("P "):
            cur["blocks"].append(("P", line[2:].strip()))
        elif line.startswith("Q "):
            cur["blocks"].append(("Q", line[2:].strip()))
    # 案卷节不进入正文；N 行已单独收集
    sections = [s for s in sections if s["head"] != "案卷与文献证据"]
    return meta, sections, notes


def styles():
    C.register_fonts()
    ss = C.build_styles()
    st = {}
    st["section_no"] = ss["section_no"]
    st["cover_title"] = ParagraphStyle(
        "CoverTitle", parent=ss["cover_title"], fontSize=26, leading=36)
    st["cover_sub"] = ParagraphStyle(
        "CoverSub", parent=ss["cover_sub"], fontSize=11, leading=18)
    st["head"] = ParagraphStyle(
        "Head", parent=ss["section_title"], fontSize=16.5, leading=24, spaceAfter=2)
    st["subhead"] = ParagraphStyle(
        "SubHead", parent=ss["section_title"], fontSize=12.8, leading=19,
        textColor=colors.HexColor("#2B4B6A"), spaceBefore=7, spaceAfter=3)
    st["prose"] = ParagraphStyle(
        "Prose", parent=ss["prose"], fontSize=10.4, leading=19.4, firstLineIndent=20.8,
        spaceAfter=5.4, wordWrap="CJK", splitLongWords=0)
    st["mirror"] = ParagraphStyle(
        "Mirror", parent=ss["prose"], fontSize=10.2, leading=18.6, firstLineIndent=0,
        leftIndent=0, textColor=C.INK_MUTED, spaceBefore=1.6, spaceAfter=6.0,
        wordWrap="CJK", splitLongWords=0)
    st["note"] = ParagraphStyle(
        "Note", parent=ss["note"], fontSize=9.0, leading=15.2, firstLineIndent=0,
        leftIndent=11, alignment=TA_LEFT, textColor=C.INK_MUTED, spaceAfter=3.6,
        wordWrap="CJK", splitLongWords=0)
    st["colophon"] = ParagraphStyle(
        "Colophon", parent=ss["prose"], fontSize=9.6, leading=17.5, firstLineIndent=0,
        alignment=TA_CENTER, textColor=C.INK_MUTED)
    return st


def mirror_block(text, st):
    p = Paragraph(f'<font color="#9E2B25">◇</font>　{text}', st["mirror"])
    avail = C.PAGE_WIDTH - C.MARGIN_L - C.MARGIN_R
    t = Table([["", p]], colWidths=[2.2 * mm, avail - 2.2 * mm])
    t.setStyle(TableStyle([
        ("LINEBEFORE", (0, 0), (0, -1), 0.8, HAIR),
        ("LEFTPADDING", (0, 0), (-1, -1), 0),
        ("RIGHTPADDING", (0, 0), (-1, -1), 0),
        ("TOPPADDING", (0, 0), (-1, -1), 1.5),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 1.5),
        ("VALIGN", (0, 0), (-1, -1), "TOP"),
    ]))
    return t


def build(out=None):
    st = styles()
    meta, sections, notes = parse(SRC)
    C.CFG["title"] = meta["title"]
    C.CFG["author"] = meta["by"]
    C.CFG["cover_pages"] = 1
    C.CFG["folio"] = "arabic"
    C.CFG["folio_start"] = 1

    story = [Spacer(1, 34 * mm),
             Paragraph(C.spaced(meta["title"]), st["cover_title"]),
             Spacer(1, 4 * mm), C.CoverDivider(), Spacer(1, 4 * mm),
             Paragraph(meta["sub"], st["cover_sub"]),
             Spacer(1, 82 * mm),
             C.AuthorWithSeal(meta["by"], meta["seal"] or meta["title"]),
             PageBreak()]

    first = True
    for sec in sections:
        if not first:
            story.append(PageBreak())
        first = False
        story.append(Spacer(1, 6 * mm))
        label, sep, title = sec["head"].partition("：")
        block = [Paragraph("　".join(list(label)), st["section_no"])]
        if title:
            block.append(Paragraph(esc(title), st["head"]))
        story.append(KeepTogether(block))
        story.append(C.SectionRule(sec["head"]))
        story.append(Spacer(1, 5 * mm))

        for kind, body in sec["blocks"]:
            if kind == "H3":
                story.append(Paragraph(esc(body), st["subhead"]))
            elif kind == "Q":
                story.append(mirror_block(esc(body), st))
            else:
                story.append(Paragraph(esc(body), st["prose"]))

    if notes:
        story.append(PageBreak())
        story.append(Spacer(1, 4 * mm))
        label, sep, title = "案卷与文献证据".partition("：")
        story.append(Paragraph("　".join(list(label)), st["section_no"]))
        story.append(Paragraph(esc(title), st["head"]))
        story.append(C.SectionRule("案卷与文献证据"))
        story.append(Spacer(1, 4 * mm))
        for n in sorted(notes):
            story.append(Paragraph(f'<super>{n}</super>　{esc(notes[n])}', st["note"]))

    story += [Spacer(1, 10 * mm), C.Ornament(span=20 * mm), Spacer(1, 4 * mm),
              C.SealMark(meta["seal"] or meta["title"], 9 * mm)]

    target = out or OUT
    os.makedirs(os.path.dirname(target), exist_ok=True)
    doc = SimpleDocTemplate(
        target, pagesize=(C.PAGE_WIDTH, C.PAGE_HEIGHT),
        leftMargin=C.MARGIN_L, rightMargin=C.MARGIN_R,
        topMargin=C.MARGIN_T, bottomMargin=C.MARGIN_B,
        title=f"{meta['title']}：{meta['sub']}", author=meta["by"], subject=meta["sub"])
    doc.build(story, canvasmaker=C.BookCanvas)
    print(f"[完成] {target}")
    return target


if __name__ == "__main__":
    a = sys.argv[1:]
    build(out=(a[a.index("--out") + 1] if "--out" in a else None))
