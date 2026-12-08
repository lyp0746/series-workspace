# -*- coding: utf-8 -*-
"""constraint-collapse 的构建配置（引擎见 _series/tools/bookkit/book.py）。"""

ROOT_NAME = 'constraint-collapse'

FRONT = [
    ('总纲\u3000先有真空球，才有塌陷', 'front_preface.html', 'preface'),
    ('导论\u3000这本书在做什么、不做什么', 'front_intro.html', 'intro'),
    ('怎么读这本书：四种读者，四条路线', 'front_howto.html', 'howto'),
    ('速查\u3000人物与案例：一章一个人，一笔账', 'front_quickref.html', 'quickref'),
    ('时间线\u3000哪一年、谁、改了什么、落在哪区', 'front_timeline.html', 'timeline'),
]

BACK = [
    ('失败学案卷\u3000八笔已经付过的账', 'back_failures.html', 'apxfail'),
    ('结语\u3000把一本书交出去之后', 'back_epilogue.html', 'apxe'),
    ('后记\u3000写这本书的人', 'back_postscript.html', 'apxp'),
    ('术语表', 'back_glossary.html', 'apxg'),
    ('案例索引', 'back_caseindex.html', 'apxci'),
    ('参考文献与延伸阅读', 'back_references.html', 'apxr'),
    ('附录 A\u3000形式化与证明', 'appendix_a.html', 'apxA'),
    ('附录 B\u3000数据与复现', 'appendix_b.html', 'apxB'),
    ('附录 C\u3000协议与稳健性', 'appendix_c.html', 'apxC'),
    ('附录 D\u3000可证伪登记簿', 'appendix_d.html', 'apxD'),
    ('附录 E\u3000工具与清单', 'appendix_e.html', 'apxE'),
    ('附录 F\u3000证据与数据缺口', 'appendix_f.html', 'apxF'),
]

# 特性开关：默认全关；打开即改变版式，改前先量页数
MERGE_PARAGRAPHS = False
FORMULA_LAB = False
FLOW_TABLES = False
PART_ART = False
EXTRA_TERMS = False

merge_paragraphs = MERGE_PARAGRAPHS
formula_lab = FORMULA_LAB
flow_tables = FLOW_TABLES
part_art = PART_ART
extra_terms = EXTRA_TERMS
front = FRONT
back = BACK
