# -*- coding: utf-8 -*-
"""E0 先导片分镜源：台词表 → shots.json。

规格见 docs/SERIES-v5.md §4：8–10 分钟，只回答「为什么世家能活一千五百年，
王朝活不过三百年」；三种资源只报名字，不解释机制；最后一刀交棒 E1 第一刀。
本文件是唯一编辑入口：改台词改这里，再重跑本脚本与 pipeline/make_voice.py。
用法：python docs/_build_shots.py
"""
import io, json, os

HERE = os.path.dirname(os.path.abspath(__file__))
FILM = os.path.dirname(HERE)
CPS = 4.45
PAD = 0.55
CAP_LINE = 18

PAPER = "隔验：粗码与裂图之间的那一层"
CITE = "据李毅芃《%s》v3.4（2026-12-10）" % PAPER

SRC_A = "SERIES-v5.md §4｜本文 §1.2–1.5"
SRC_B = "SERIES-v5.md §4｜本文 §2／§7.1"
SRC_C = "SERIES-v5.md §4｜本文 §8／§11"
SRC_END = "片尾｜署名与授权"

IV = {
    "scales": [1.0, 1.6, 2.6],
    "jumps": [0.0, 2.4, 5.2],
    "hold_frames": 14,
    "last_hold": 60,
    "pulse": [0.55, 2],
    "origin": [0.3, 0.35]
}


def Ti(t, x=0.0, y=0.0, size=92):
    return {"k": "title", "t": t, "x": x, "y": y, "size": size}


def Su(t, x=0.0, y=0.24, size=44):
    return {"k": "sub", "t": t, "x": x, "y": y, "size": size}


def Tx(t, x=0.0, y=0.16, size=46):
    return {"k": "text", "t": t, "x": x, "y": y, "size": size}


def Nu(t, x, y, size=84, c="ink", roll=False):
    e = {"k": "num", "t": t, "x": x, "y": y, "size": size, "c": c}
    if roll:
        e["roll"] = True
    return e


def Bd(t, y, c, w=0.34, h=0.05, x=0.0, frm=None, brk=None):
    e = {"k": "band", "t": t, "x": x, "y": y, "w": w, "c": c, "h": h}
    if frm is not None:
        e["frm"] = frm
    if brk is not None:
        e["brk"] = brk
    return e


def Grp(y, w=0.9, h=0.06, frm=0.0):
    return {"k": "band", "t": "", "x": 0.0, "y": y, "w": w, "h": h, "frm": frm,
            "grp": [{"t": "书", "w": 0.34, "c": "a"},
                    {"t": "兵", "w": 0.34, "c": "b"},
                    {"t": "账本", "w": 0.34, "c": "c"}]}


def Box(t, x, y, on, w=0.32, h=0.16):
    return {"k": "box", "t": t, "x": x, "y": y, "w": w, "h": h, "on": on}


# ── 幕 A 开篇：一张纸，三个名字（30 刀）──────────────────────
A = [
    ("先看一张纸。纸上有三个名字，每个名字后面跟着一个官职。",
     [Ti("一张纸"), Su("三个名字，三个官职", y=0.3)],
     {"spk": "B", "src": SRC_A, "year": -221}),
    ("这张纸叫谱牒。记着家里几代人的名字和官职，一代一代往下添，添满了换一张新的。",
     [Ti("谱牒"), Su("几代人的名字和官职", y=0.3)],
     {"spk": "A", "src": SRC_A}),
    ("就这么一张纸，能有什么用？",
     [Ti("一张纸，有什么用？", size=80)],
     {"spk": "A", "src": SRC_A}),
    ("它比写下它的那个王朝活得久。这一集要问的，就是它凭什么活得比王朝久。",
     [Su("比王朝活得久", y=0.16, size=52), Su("一张纸，比一个国更耐", y=0.32, size=44)],
     {"spk": "B", "src": SRC_A}),
    ("凭什么？先说王朝。一个王朝能活多久？",
     [Ti("一个王朝，能活多久？", size=72)],
     {"spk": "A", "src": SRC_A, "extra": 1.2}),
    ("两三百年。开国那批人一死，规矩就跟着改；改到最后，连国号都换了。",
     [Nu("300", 0.0, 0.1, 120, "ink", roll=True), Su("年：一个王朝的大致寿命", y=0.46, size=42)],
     {"spk": "B", "src": SRC_A, "year": 220}),
    ("那一个家族呢？",
     [Ti("那一个家族呢", size=88)],
     {"spk": "A", "src": SRC_A}),
    ("一千五百年。从秦到宋，王朝换了十几个，这家人还在，纸上还在添名字。",
     [Nu("1500", 0.0, 0.08, 116, "gold", roll=True), Nu("300", 0.40, 0.08, 116, "ink", roll=True),
      Su("这张纸：一千五百年", y=0.44, size=40), Su("一个王朝：三百年", y=0.54, size=40)],
     {"spk": "B", "src": SRC_A, "interrupt": IV}),
    ("王朝倒了，官职作废；这张纸还在。",
     [Ti("王朝倒了，官职作废", size=64), Su("这张纸还在", y=0.32, size=52)],
     {"spk": "B", "src": SRC_A, "key": True, "breathe": "still"}),
    ("在谁手里？它为什么没跟着王朝一起倒？",
     [Ti("在谁手里", size=76)],
     {"spk": "A", "src": SRC_A}),
    ("它不在皇帝手里，在这家人自己的箱子里。皇帝给的东西，皇帝随时能收回去。",
     [Su("不在皇帝手里", y=0.16, size=52), Su("在自己的箱子里", y=0.32, size=44)],
     {"spk": "B", "src": SRC_A}),
    ("那箱子里传下来的东西，皇帝就收不走？",
     [Ti("皇帝收不走？", size=76)],
     {"spk": "A", "src": SRC_A}),
    ("收不走。官职是写在纸上的，可写官职的那支笔，握在这家人自己手里。",
     [Su("笔在自己手里", y=0.16, size=50)],
     {"spk": "B", "src": SRC_A}),
    ("我还是不太懂。官职不是朝廷封的吗？",
     [Ti("官职是朝廷封的", size=76)],
     {"spk": "A", "src": SRC_A}),
    ("是朝廷封的。所以纸上分两列：左边一列官职，靠皇帝；右边一列名字，靠儿孙。",
     [Box("官职", 0.0, 0.16, True), Box("名字", 0.38, 0.16, False)],
     {"spk": "B", "src": SRC_A}),
    ("这两列，差别到底在哪？",
     [Ti("两列，差在哪", size=80)],
     {"spk": "A", "src": SRC_A}),
    ("官职那一列会空。王朝一换，那一列就没人补得上；名字那一列不会空，儿子接父亲。",
     [Box("官职：会空", 0.0, 0.16, False), Box("名字：不会空", 0.38, 0.16, True)],
     {"spk": "B", "src": SRC_A}),
    ("所以这张纸，是家族自己在往下续？",
     [Ti("自己往下续", size=80)],
     {"spk": "A", "src": SRC_A}),
    ("对。它记的不是皇帝给过什么，是这家人自己还有谁。",
     [Su("记的不是皇帝给过什么", y=0.16, size=44), Su("是自己还有谁", y=0.32, size=52)],
     {"spk": "B", "src": SRC_A}),
    ("纸靠的不是官职，是名字能续下去。",
     [Ti("名字能续下去", size=72), Su("纸靠的不是官职", y=0.32, size=44)],
     {"spk": "B", "src": SRC_A, "key": True, "breathe": "still"}),
    ("可名字谁都能写。凭什么这家的名字写得下去，别人家的写不下去？",
     [Ti("凭什么写不下去", size=76)],
     {"spk": "A", "src": SRC_A}),
    ("这就是要紧的地方。名字要写得下去，这家人手里得有三样别人拿不走的东西。",
     [Su("三样别人拿不走的东西", y=0.20, size=54)],
     {"spk": "B", "src": SRC_A}),
    ("哪三样？",
     [Ti("哪三样", x=0.1, size=96)],
     {"spk": "A", "src": SRC_A}),
    ("书、兵、账本。三样都记在纸上，可三样都不是纸上长出来的。",
     [Bd("书", 0.14, "a", 0.14, 0.06), Bd("兵", 0.26, "b", 0.14, 0.06), Bd("账本", 0.38, "c", 0.14, 0.06)],
     {"spk": "B", "src": SRC_A}),
    ("这些纸，现在还看得到吗？",
     [Ti("还看得到吗", size=80)],
     {"spk": "A", "src": SRC_A}),
    ("看得到一部分。有的被抄进别人的书里，有的还压在箱底；一处烧了，另一处还在。看得见的，才有得算。",
     [Su("一部分在别人的书里", y=0.14, size=44), Su("一部分还压在箱底", y=0.26, size=44),
      Su("看得见的，才有得算", y=0.38, size=46)],
     {"spk": "B", "src": SRC_A}),
    ("所以这一集说的世家，不是所有大家族，是纸上还留得下名字的那些。",
     [Su("不是所有大家族", y=0.16, size=46), Su("是纸上还留得下名字的", y=0.30, size=46)],
     {"spk": "B", "src": SRC_A}),
    ("那到底什么叫世家？",
     [Ti("什么叫世家", x=0.1, size=88)],
     {"spk": "A", "src": SRC_A}),
    ("换朝代也还在，家里的东西用掉还能再长出来的那种家族，才叫世家。",
     [Su("换朝代也还在", y=0.14, size=48), Su("东西用掉还能再长", y=0.26, size=48),
      Bd("世家", 0.42, "gold", 0.18, 0.06)],
     {"spk": "B", "src": SRC_A}),
    ("那这一集，先讲哪一样？",
     [Ti("先讲哪一样", size=76)],
     {"spk": "A", "src": SRC_A}),
]

# ── 幕 B 三种资源：书、兵、账本（37 刀）────────────────────
B = [
    ("三样都讲，一样二十秒。第一样，是书。家里有人读得懂经书，别人遇到礼制上的事，就得来问这家人。",
     [Bd("第一样：书", 0.14, "a", 0.28, 0.06), Su("别人得来回问", y=0.34, size=48)],
     {"spk": "B", "src": SRC_B}),
    ("问一次，这就算有了？",
     [Ti("问一次，就算有了？", size=76)],
     {"spk": "A", "src": SRC_B}),
    ("问一次不算。难的是下一代还有人读得懂。用掉一次，没了还能再长出来；别的家族，长不出来。",
     [Su("用掉一次，还能再长", y=0.14, size=52), Bd("书", 0.32, "a", 0.4, 0.06, frm=0.12),
      Su("别的家族长不出来", y=0.44, size=42)],
     {"spk": "B", "src": SRC_B}),
    ("怎么长出来？",
     [Ti("怎么长出来", size=84)],
     {"spk": "A", "src": SRC_B}),
    ("收学生，抄书，把读法一句一句教下去。老师死了，学生还在，书还在。",
     [Su("收学生", y=0.16, size=48), Su("抄书，一句一句教下去", y=0.30, size=48)],
     {"spk": "B", "src": SRC_B}),
    ("那要教多久，才算长出来了？",
     [Ti("要教多久", size=80)],
     {"spk": "A", "src": SRC_B}),
    ("两三代人。教不出来，这一样就断了；教出来，它自己会往下长。",
     [Su("两三代人", y=0.14, size=52), Su("教出来，自己会往下长", y=0.30, size=46)],
     {"spk": "B", "src": SRC_B}),
    ("断了会怎样？",
     [Ti("断了会怎样", size=80)],
     {"spk": "A", "src": SRC_B}),
    ("断了就只剩名字。名字底下没有东西撑着，纸传得下去，人也留不住；留住的只是几个字。",
     [Su("只剩名字", y=0.14, size=52), Su("名字底下没有东西撑着", y=0.30, size=46),
      Su("留住的只是几个字", y=0.44, size=42)],
     {"spk": "B", "src": SRC_B}),
    ("第二样，是兵。家里养得起人，守得住门。乱世里，别人抢不走这家的粮。",
     [Bd("第二样：兵", 0.14, "b", 0.28, 0.06), Su("养得起人，守得住门", y=0.34, size=48)],
     {"spk": "B", "src": SRC_B}),
    ("兵不会被收走吗？",
     [Ti("兵不会被收走吗", size=76)],
     {"spk": "A", "src": SRC_B}),
    ("会被收走。可人还在，田还在；过几年，又养得起一支。",
     [Su("人还在", y=0.16, size=52), Su("田还在", y=0.32, size=52)],
     {"spk": "B", "src": SRC_B}),
    ("所以兵也能再长？",
     [Ti("兵也能再长？", size=80)],
     {"spk": "A", "src": SRC_B}),
    ("能。它长得慢，长在自己地上，不长在别人的命令上。命令一撤，兵就散；地还在，兵就回来。",
     [Su("长在自己地上", y=0.14, size=52), Su("不长在别人的命令上", y=0.30, size=46),
      Su("地还在，兵就回来", y=0.44, size=42)],
     {"spk": "B", "src": SRC_B}),
    ("第三样，是账本。记着谁家欠粮，谁家欠人；官府要收税，也得翻这家的账。",
     [Bd("第三样：账本", 0.14, "c", 0.28, 0.06), Su("官府也得翻这家的账", y=0.34, size=48)],
     {"spk": "B", "src": SRC_B}),
    ("账本也会没？",
     [Ti("账本也会没？", size=80)],
     {"spk": "A", "src": SRC_B}),
    ("会。火烧过，水泡过，抄错一页就全乱。可只要地还在，账能重新记一遍。",
     [Su("火烧过，水泡过", y=0.14, size=46), Su("只要地还在，账能重记一遍", y=0.28, size=46)],
     {"spk": "B", "src": SRC_B}),
    ("书、兵、账本，三样都要有吗？",
     [Grp(0.18), Su("三样都要有吗？", y=0.40, size=44)],
     {"spk": "A", "src": SRC_B}),
    ("不一定。有一两样，就撑得过一两次改朝换代；三样都没有，一次就散，散得干干净净，纸上什么都不剩。",
     [Su("有一两样就够", y=0.14, size=50), Su("撑得过一两次改朝换代", y=0.28, size=46),
      Su("都没有，一次就散", y=0.42, size=46)],
     {"spk": "B", "src": SRC_B}),
    ("那三样都有的，多吗？",
     [Ti("三样都有的，多吗？", size=76)],
     {"spk": "A", "src": SRC_B}),
    ("少。多数家族只有一两样，多数在乱世里就断了。三样齐全的，几百年里也就那么几家，名字一直留在纸上。",
     [Su("多数只有一两样", y=0.14, size=46), Su("多数在乱世里就断了", y=0.28, size=46),
      Su("几百年里就那么几家", y=0.42, size=46)],
     {"spk": "B", "src": SRC_B}),
    ("三样并排放，哪一样最硬？",
     [Ti("哪一样最硬？", size=84)],
     {"spk": "A", "src": SRC_B}),
    ("三样都硬，硬在同一个地方：用掉一次，还能再长一次。",
     [Su("硬在同一个地方", y=0.16, size=50), Su("用掉一次，还能再长一次", y=0.32, size=46)],
     {"spk": "B", "src": SRC_B}),
    ("三样东西，用掉一次，还能再长一次。",
     [Ti("用掉一次，还能再长一次", size=64)],
     {"spk": "B", "src": SRC_B, "key": True, "breathe": "still"}),
    ("那世家靠的不是官大，是这三样能自己长回来？",
     [Su("不是官大", y=0.16, size=52), Su("是能自己长回来", y=0.32, size=52)],
     {"spk": "A", "src": SRC_B}),
    ("前半句对。可还有一半，藏在这张纸上，得回头看纸。",
     [Ti("还有一半在纸上", size=76)],
     {"spk": "B", "src": SRC_B}),
    ("纸？纸不是只有名字和官职吗？",
     [Ti("纸不是只有名字和官职吗", size=64)],
     {"spk": "A", "src": SRC_B}),
    ("后来变了。有人把官职那一列，整列抹掉了。",
     [Box("官职", 0.0, 0.16, True), Box("名字", 0.38, 0.16, False)],
     {"spk": "B", "src": SRC_B}),
    ("谁抹的？",
     [Ti("谁抹的", x=0.1, size=92)],
     {"spk": "A", "src": SRC_B}),
    ("改朝换代的人。新朝廷要清旧账，第一刀就砍在官职上，砍得又快又干净。",
     [Bd("官职", 0.18, "ink", 0.42, 0.06, brk=0.5), Su("第一刀砍在官职上", y=0.42, size=46)],
     {"spk": "B", "src": SRC_B, "year": 618, "breathe": "blank"}),
    ("那这张纸，不就废了？",
     [Ti("纸不就废了？", size=80)],
     {"spk": "A", "src": SRC_B}),
    ("没废。官职抹掉以后，名字那一列还在，而且接着往下写。",
     [Box("官职：抹掉", 0.0, 0.16, False), Box("名字：还在", 0.38, 0.16, True)],
     {"spk": "B", "src": SRC_B}),
    ("官职抹掉了，名字还在。",
     [Ti("官职抹掉了，名字还在", size=72)],
     {"spk": "B", "src": SRC_B, "key": True, "breathe": "still"}),
    ("这说明什么？",
     [Ti("这说明什么", size=84)],
     {"spk": "A", "src": SRC_B}),
    ("说明这张纸真正靠的，从来不是官职。朝廷能拿走官职，拿不走续名字这件事；纸上只剩名字，纸反而更硬。",
     [Su("真正靠的不是官职", y=0.14, size=50), Su("拿不走续名字这件事", y=0.28, size=48),
      Su("只剩名字，纸更硬", y=0.42, size=44)],
     {"spk": "B", "src": SRC_B}),
    ("可名字续下去，别人凭什么认这家人？",
     [Ti("凭什么认这家人", size=76)],
     {"spk": "A", "src": SRC_B}),
    ("这就是下一集要算的账。这一集只到这儿：纸比王朝活得久。",
     [Su("下一集要算的账", y=0.16, size=48), Su("纸比王朝活得久", y=0.32, size=52)],
     {"spk": "B", "src": SRC_B}),
]

# ── 幕 C 边界：测得出与测不出（25 刀）──────────────────────
C = [
    ("那我怎么知道，这张纸真的一直在，不是后人补出来的？",
     [Ti("不是后人补出来的？", size=68)],
     {"spk": "A", "src": SRC_C}),
    ("看它被抄过几次。抄一次，说明有人要靠它办事；抄的人越多，越难凭空补出来。",
     [Su("看它被抄过几次", y=0.16, size=50), Su("抄的人越多，越难补", y=0.32, size=46)],
     {"spk": "B", "src": SRC_C}),
    ("抄本能证明什么？",
     [Ti("抄本能证明什么", size=76)],
     {"spk": "A", "src": SRC_C}),
    ("证明它在用。一张不用的纸，没人抄，也传不下来；用过的纸，才有人肯花力气抄，抄本一多，年代也对得上。",
     [Su("证明它在用", y=0.14, size=52), Su("不用的纸，没人抄", y=0.28, size=46),
      Su("抄本一多，年代也对得上", y=0.42, size=42)],
     {"spk": "B", "src": SRC_C}),
    ("那能算出什么数？",
     [Ti("能算出什么数", size=80)],
     {"spk": "A", "src": SRC_C}),
    ("三个数：这张纸传了几代，跨了几个王朝，被抄过几本。",
     [Su("传了几代", y=0.14, size=46), Su("跨了几个王朝", y=0.26, size=46),
      Su("被抄过几本", y=0.38, size=46)],
     {"spk": "B", "src": SRC_C}),
    ("测得出几百年，测不出哪年算世家",
     [Ti("测得出几百年", size=64), Su("测不出哪年算世家", y=0.32, size=44)],
     {"spk": "B", "src": SRC_C, "key": True, "breathe": "still"}),
    ("为什么测不出？",
     [Ti("为什么测不出", size=80)],
     {"spk": "A", "src": SRC_C}),
    ("因为算不算世家，是判据问题，不是年代问题。纸一直在，可它从哪一年开始算数，材料里没写，谁也不敢替它写。",
     [Su("是判据问题", y=0.14, size=50), Su("不是年代问题", y=0.28, size=50),
      Su("材料里没写，谁也不敢替它写", y=0.42, size=40)],
     {"spk": "B", "src": SRC_C}),
    ("那几个数，误差有多大？",
     [Ti("误差有多大", size=80)],
     {"spk": "A", "src": SRC_C}),
    ("抄本年代对不上，能差几十年。差几十年，结论就得松一档，所以只报几百年，不报具体年；能报的是区间，不是点。",
     [Su("能差几十年", y=0.14, size=50), Su("只报几百年，不报具体年", y=0.28, size=46),
      Su("能报的是区间，不是点", y=0.42, size=42)],
     {"spk": "B", "src": SRC_C}),
    ("这样报，会不会太保守？",
     [Ti("会不会太保守", size=80)],
     {"spk": "A", "src": SRC_C}),
    ("保守，但错不了。把不知道的说成知道，比说得少更糟；说少了，观众还能自己往下问。",
     [Su("保守，但错不了", y=0.14, size=52), Su("说少了，观众还能往下问", y=0.30, size=44)],
     {"spk": "B", "src": SRC_C}),
    ("没写，那就是不知道？",
     [Ti("那就是不知道", size=80)],
     {"spk": "A", "src": SRC_C}),
    ("不知道。缺的是判据：什么样的家族算世家，什么不算。这一半，这一集交不出来；交不出来，就不装作交得出来。",
     [Su("缺的是判据", y=0.10, size=50), Su("什么算，什么不算", y=0.20, size=46),
      {"k": "grey", "t": "", "x": 0.0, "y": 0.30, "w": 0.30, "h": 0.022},
      Su("这一半，交不出来", y=0.46, size=42)],
     {"spk": "B", "src": SRC_C}),
    ("交不出来，还敢讲？",
     [Ti("交不出来，还敢讲？", size=76)],
     {"spk": "A", "src": SRC_C}),
    ("讲得出的是它活了一千五百年；讲不出的是它凭什么算数。两件事分开说，才不糊，才不会让人觉得什么都测出来了。",
     [Su("讲得出的：一千五百年", y=0.14, size=48), Su("讲不出的：凭什么算数", y=0.28, size=48),
      Su("分开说，才不糊", y=0.42, size=44)],
     {"spk": "B", "src": SRC_C}),
    ("这张纸活了一千五百年，王朝没有。",
     [Ti("活了一千五百年", size=64), Su("王朝没有", y=0.32, size=48)],
     {"spk": "B", "src": SRC_C, "key": True, "breathe": "still"}),
    ("那这张纸，最后去了哪？",
     [Ti("最后去了哪", size=80)],
     {"spk": "A", "src": SRC_C}),
    ("回到同一个箱子。同一张纸，同一行名字，接着往下写。",
     [Box("官职：抹掉", 0.0, 0.16, False), Box("名字：还在", 0.38, 0.16, True),
      Su("回到同一个箱子", y=0.44, size=44)],
     {"spk": "B", "src": SRC_C, "year": 1279}),
    ("就这么一直写下去？",
     [Ti("一直写下去？", size=84)],
     {"spk": "A", "src": SRC_C}),
    ("一直写。写到后来，纸比写它的人活得久。这就是这一集能给的答案。",
     [Su("纸比写它的人活得久", y=0.18, size=52), Su("这就是这一集能给的答案", y=0.34, size=44)],
     {"spk": "B", "src": SRC_C, "breathe": "still"}),
    ("那怎么判断一个家族算不算世家？",
     [Ti("怎么判断算不算世家", size=64)],
     {"spk": "A", "src": SRC_C}),
    ("下一集给判据。这一集只到这里。",
     [Ti("下一集给判据", size=72)],
     {"spk": "B", "src": SRC_C}),
    ("本片音乐 Rest Now，作者 Eugenio Mininni，来自 Mixkit，免费商用。配音与混音参数见片目配置。",
     [Su("配音｜edge-tts A／B", y=0.14, size=38),
      Su("BGM｜Rest Now｜Eugenio Mininni", y=0.28, size=38),
      Su("Mixkit｜免费商用｜不冒充真人", y=0.42, size=36)],
     {"spk": "D", "src": SRC_END}),
]


def _wem(s):
    """估宽（em）：中文 1，西文 0.55。与渲染器 fit() 同口径。"""
    return sum(1.0 if ord(ch) > 0x2E7F else 0.55 for ch in s)


def _wto(text, i, j):
    return _wem(text[i:j])


def _cuts(text, lines):
    """把 text 切成 ≤lines 段，每段 ≤18 em，尽量均分且落在标点上。"""
    P, n, i, left, cuts = "。？！；，、：」", len(text), 0, lines, []
    while i < n and left > 0:
        rest = _wto(text, i, n)
        if left == 1 or rest <= CAP_LINE:
            cuts.append(n)
            break
        lo, hi, ideal = max(1.0, rest - (left - 1) * CAP_LINE), CAP_LINE, rest / left
        bp = bsp = bcj = ba = None
        j, w = i, 0.0
        while j < n:
            w += 1.0 if ord(text[j]) > 0x2E7F else 0.55
            j += 1
            if w > hi + 1e-9:
                break
            if w < lo - 1e-9:
                continue
            pv, nx = text[j - 1], (text[j] if j < n else "")
            if pv in P:
                bp = j if bp is None or abs(w - ideal) < abs(_wto(text, i, bp) - ideal) else bp
            elif pv == " " or nx == " ":
                bsp = j if bsp is None or abs(w - ideal) < abs(_wto(text, i, bsp) - ideal) else bsp
            elif not (ord(pv) <= 0x2E7F and nx and ord(nx) <= 0x2E7F):
                bcj = j if bcj is None or abs(w - ideal) < abs(_wto(text, i, bcj) - ideal) else bcj
            else:
                ba = j if ba is None or abs(w - ideal) < abs(_wto(text, i, ba) - ideal) else ba
        cut = bp or bsp or bcj or ba or j
        cuts.append(cut)
        i, left = cut, left - 1
    return cuts


def split_caps(text):
    """切成 ≤18 em、≤3 行，行首不落标点。3 行是硬上限：4 行必压时间轴。"""
    if _wem(text) <= CAP_LINE:
        return [text]
    lines = max(1, min(3, int(-(-_wem(text) // CAP_LINE))))
    caps, prev = [], 0
    for c in _cuts(text, lines):
        caps.append(text[prev:c])
        prev = c
    while len(caps) > 1:
        moved = False
        for k in range(1, len(caps)):
            if caps[k] and caps[k][0] in "。？！；，、：」" and _wem(caps[k - 1] + caps[k][0]) <= CAP_LINE:
                caps[k - 1] += caps[k][0]
                caps[k] = caps[k][1:]
                moved = True
        if not moved:
            break
    return [c for c in caps if c]


META = {
    "title": "三种世家：一千五百年的动力学",
    "credit": {"paper": PAPER, "author": "李毅芃", "version": "v3.4",
               "date": "2026-12-10", "series": "三种世家：一千五百年的动力学"},
    "credit_sec": 3.0,
    "playhead": True,
    "snapshot": "三种世家｜秦到宋的一千五百年",
    "source": "三种世家：一千五百年的动力学｜E0《先导：一千五百年》｜台词与口径见 docs/E0-script.md",
    "footer": "隔验｜三种世家：一千五百年的动力学｜E0",
    "timeline": {
        "from": -221,
        "to": 1279,
        "marks": [
            {"year": -221, "label": "秦并天下", "at": "e0-001"},
            {"year": 220, "label": "汉亡", "at": "e0-006"},
            {"year": 618, "label": "唐", "at": "e0-060"},
            {"year": 1279, "label": "宋亡", "at": "e0-087"}
        ]
    },
    "profile": {"cols": [], "rows": []},
    "check": {
        "acts": 3,
        "total_sec": [480, 620],
        "beats_min": 80,
        "beat_sec": [4.0, 14.0],
        "voice_chars": [2200, 2500],
        "required_phrases": ["一千五百年", "书、兵、账本", "纸比王朝活得久"],
        "key_count": 6,
        "interrupt_at": "e0-008",
        "interrupt_scales": [1.0, 1.6, 2.6],
        "timeline": [-221, 1279],
        "title_contains": "一千五百年",
        "credits": ["Rest Now", "Eugenio Mininni", "Mixkit", "配音"],
        "credit_bgm": ["Rest Now", "Eugenio Mininni"],
        "special": {
            "e0-008": {"text": ["一千五百年"]},
            "e0-024": {"text": ["书", "兵", "账本"]},
            "e0-082": {"grey": True}
        }
    },
    "voices": {
        "A": {"voice": "zh-CN-XiaoxiaoNeural", "rate": "+0%"},
        "B": {"voice": "zh-CN-YunjianNeural", "rate": "+3%"},
        "D": {"voice": "zh-CN-YunjianNeural", "rate": "-5%"}
    },
    "sources": [
        "docs/SERIES-v5.md §4（E0 规格）",
        "本文 §1.2–1.5／§2／§7.1／§8／§11",
        "table_schools.md",
        "BGM：Rest Now｜Eugenio Mininni｜Mixkit"
    ],
    "note": "stage 2 由 docs/_build_shots.py 生成：91 刀 ＋ 片尾署名 1 刀；台词逐刀一一对应，改台词重跑本脚本与 make_voice.py。"
}

TITLES = {"A": "开篇：一张纸，三个名字", "B": "三种资源：书、兵、账本", "C": "边界：测得出与测不出"}


def beat_of(i, text, els, opts):
    sec = float(opts.get("sec") or 0)
    if not sec:
        extra = float(opts.get("extra") or 0)
        sec = round(max(4.2, min(13.9, len(text) / CPS + PAD + extra)), 2)
    b = {"id": "e0-%03d" % i, "sec": sec, "spk": opts.get("spk") or "B",
         "src": opts.get("src") or META["source"],
         "caps": opts.get("caps") or ([text] if opts.get("key") else split_caps(text)),
         "voice": text, "els": els}
    for k, v in opts.items():
        if k in ("sec", "extra", "spk", "caps"):
            continue
        b[k] = v
    return b


def build():
    acts, i = [], 0
    for aid, rows in (("A", A), ("B", B), ("C", C)):
        beats = []
        for text, els, opts in rows:
            i += 1
            beats.append(beat_of(i, text, els, opts))
        acts.append({"id": aid, "title": TITLES[aid],
                     "sec": round(sum(b["sec"] for b in beats), 2), "beats": beats})
    meta = dict(META)
    meta["check"] = dict(meta.get("check") or {})
    meta["check"]["credit_paper"] = "李毅芃《%s》" % PAPER
    acts[-1]["beats"][-1]["src"] = (acts[-1]["beats"][-1].get("src") or META["source"]) + "｜" + CITE
    return {"meta": meta, "acts": acts}


def script_md(m):
    """台词表：与 shots.json 同源，逐刀一行。"""
    out = ["# E0 台词表（先导）", "",
           "> 本表由 `docs/_build_shots.py` 生成，与 `shots.json` 同源；改台词请改脚本后重跑。",
           "> 规格：`docs/SERIES-v5.md` §4——8–10 分钟，只回答「世家为什么活一千五百年、王朝活不过三百年」；",
           "> 三种资源只报名字，不解释机制；最后一刀交棒 E1 第一刀（什么才算世家）。", ""]
    beats = [b for a in m["acts"] for b in a["beats"]]
    total = sum(b["sec"] for b in beats)
    out.append("- 论文：李毅芃《%s》v3.4（2026-12-10）" % PAPER)
    out.append("- 刀数 %d｜总长 %.2f s（%.1f 分钟）｜说词 %d 字（%.2f 字/秒）"
               % (len(beats), total, total / 60, sum(len(b["voice"]) for b in beats),
                  sum(len(b["voice"]) for b in beats) / total))
    out.append("- 声部：A 问｜B 答｜D 旁白（片尾署名）")
    out.append("")
    for a in m["acts"]:
        out.append("## 幕 %s｜%s（%.1f s）" % (a["id"], a["title"], a["sec"]))
        out.append("")
        out.append("| 刀 | 声部 | 秒 | 台词 | 字幕 | 出处 |")
        out.append("|---|---|---|---|---|---|")
        for b in a["beats"]:
            caps = "／".join(b["caps"])
            out.append("| %s | %s | %.2f | %s | %s | %s |"
                       % (b["id"], b["spk"], b["sec"], b["voice"], caps, b["src"]))
        out.append("")
    return "\n".join(out) + "\n"


if __name__ == "__main__":
    m = build()
    p = os.path.join(FILM, "shots.json")
    io.open(p, "w", encoding="utf-8").write(
        json.dumps(m, ensure_ascii=False, indent=1) + "\n")
    s = os.path.join(HERE, "E0-script.md")
    io.open(s, "w", encoding="utf-8").write(script_md(m))
    beats = [b for a in m["acts"] for b in a["beats"]]
    print("shots.json %d 幕｜%d 刀｜%.2f s｜说词 %d 字" % (
        len(m["acts"]), len(beats), sum(b["sec"] for b in beats),
        sum(len(b["voice"]) for b in beats)))