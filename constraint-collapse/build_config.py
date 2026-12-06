# -*- coding: utf-8 -*-
"""constraint-collapse 的构建配置（引擎见 _series/tools/bookkit/book.py）。

状态：章目未定。FRONT/BACK 先留空；等正文成形再补 front_/back_ 文件。
"""

ROOT_NAME = 'constraint-collapse'

FRONT = []   # 待写：总纲、导论、怎么读、速查
BACK = []    # 待写：结语、术语表、参考文献、附录 A—F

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
