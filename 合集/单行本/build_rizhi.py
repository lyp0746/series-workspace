# -*- coding: utf-8 -*-
"""《风至录》单行本：日记与问对体（A5，与两本散文/诗集同一套字与色，但版式另立）。

为什么另立一个 builder：那两本是「散文」与「六体诗集」的版式（A4、朱砂章、每体一页）。
《风至录》是日记＋问对，版式要说三件事：
  1. 时间是主角 → 每节先给一行日期戳（等宽、疏排、朱砂细线），再给节题；
  2. 声音要分得开 → 「记」用正常正文；「镜像」的答话缩进、加一道左侧细线、颜色压灰；
  3. 它是给自己看的工作日志 → 不要章首大装饰，页眉只留书名，页码压到页脚中央。

用法：
    "$PY" build_rizhi.py
    "$PY" build_rizhi.py --out 某路径.pdf
"""
import io
import os
import re
import sys

from reportlab.lib import colors
from reportlab.lib.units import mm
from reportlab.lib.enums import TA_JUSTIFY, TA_LEFT, TA_CENTER
from reportlab.lib.styles import ParagraphStyle
from reportlab.platypus import (SimpleDocTemplate, Paragraph, Spacer, PageBreak,
                                KeepTogether, Table, TableStyle)

import common as C

HERE = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.join(HERE, "风至录.md")
OUT = os.path.join(HERE, "out", "风至录：五十七天的日记与问对.pdf")

# —— A5 开本：日记本的样子；只改这四行与页边距，字体与配色仍取 common.py ——
C.PAGE_WIDTH, C.PAGE_HEIGHT = 148 * mm, 210 * mm
C.MARGIN_L, C.MARGIN_R = 19 * mm, 17 * mm
C.MARGIN_T, C.MARGIN_B = 20 * mm, 18 * mm

CINNABAR = getattr(C, "CINNABAR", colors.HexColor("#9E2B25"))
HAIR = colors.HexColor("#D9D2C2")


def parse(path):
    meta = {"title": "", "sub": "", "by": "李毅芃", "seal": ""}
    sections, cur = [], None
    for raw in io.open(path, encoding="utf-8").read().split("\n"):
        line = raw.rstrip()
        if not line.strip():
            continue
        for k, tag in (("title", "# "), ("sub", "SUB "), ("by", "BY "), ("seal", "SEAL ")):
            if line.startswith(tag):
                meta[k] = line[len(tag):].strip()
                break
        else:
            if line.startswith("## "):
                cur = {"head": line[3:].strip(), "date": "", "blocks": []}
                sections.append(cur)
            elif cur is not None and line.startswith("DATE "):
                cur["date"] = line[5:].strip()
            elif cur is not None:
                for tag in ("P", "Q"):
                    if line.startswith(tag + " "):
                        cur["blocks"].append((tag, line[len(tag) + 1:].strip()))
                        break
    return meta, sections


def styles():
    C.register_fonts()
    ss = C.build_styles()
    st = {}
    st["cover_series"] = ParagraphStyle(
        "CoverSeries", parent=ss["note"], fontName=C.SERIF, fontSize=9, leading=14,
        alignment=TA_LEFT, textColor=C.INK_LIGHT, spaceAfter=0)
    st["cover_title"] = ParagraphStyle(
        "CoverTitle", parent=ss["cover_title"], fontSize=26, leading=36)
    st["cover_sub"] = ParagraphStyle(
        "CoverSub", parent=ss["cover_sub"], fontSize=11, leading=18)
    st["date"] = ParagraphStyle(
        "Date", parent=ss["note"], fontName=C.SERIF, fontSize=9.4, leading=14,
        alignment=TA_LEFT, textColor=CINNABAR, spaceBefore=0, spaceAfter=3)
    st["head"] = ParagraphStyle(
        "Head", parent=ss["section_title"], fontSize=16.5, leading=24, spaceAfter=2)
    st["prose"] = ParagraphStyle(
        "Prose", parent=ss["prose"], fontSize=10.4, leading=19.4, firstLineIndent=20.8,
        spaceAfter=5.4)
    st["mirror"] = ParagraphStyle(
        "Mirror", parent=ss["prose"], fontSize=10.2, leading=18.6, firstLineIndent=0,
        leftIndent=0, textColor=C.INK_MUTED, spaceBefore=1.6, spaceAfter=6.0)
    st["mark"] = ParagraphStyle("Mark", parent=ss["note"], fontSize=9,
                                alignment=TA_LEFT, textColor=C.INK_LIGHT)
    st["colophon"] = ParagraphStyle(
        "Colophon", parent=ss["prose"], fontSize=9.6, leading=17.5, firstLineIndent=0,
        alignment=TA_CENTER, textColor=C.INK_MUTED)
    return st


def mirror_block(text, st):
    """问对里的「镜像」：左侧一道细线 + 朱砂小菱形，字压灰，像另一个人在说话。"""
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
    meta, sections = parse(SRC)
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
        if sec["date"]:
            story.append(Paragraph(C.spaced(sec["date"]), st["date"]))
        story.append(Paragraph(sec["head"], st["head"]))
        story.append(C.SectionRule(sec["head"]))
        story.append(Spacer(1, 5 * mm))
        for kind, body in sec["blocks"]:
            if kind == "Q":
                story.append(mirror_block(body, st))
            else:
                story.append(Paragraph(body, st["prose"]))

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
