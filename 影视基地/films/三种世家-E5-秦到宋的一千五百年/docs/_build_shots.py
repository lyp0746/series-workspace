# -*- coding: utf-8 -*-
"""E5《秦到宋的一千五百年》shots.json 生成器。

台词逐 turn 来自 docs/E5-brief.md；版式、字号、动效统一走 pipeline/layout.py。
本文件只负责：把台词切刀、算刀长、写论证元素、落时间轴标记。
"""
import hashlib, io, json, os, subprocess, sys

HERE = os.path.dirname(os.path.abspath(__file__))
FILM = os.path.dirname(HERE)
sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(FILM)), "pipeline"))
from layout import lay  # noqa: E402  v6 版式：落点／字号／动效统一走 pipeline/layout.py
CPS = 4.45
PAD = 0.55
CAP_LINE = 18

TITLE = "三种世家：一千五百年的动力学"
SNAPSHOT = "三种世家｜秦到宋的一千五百年"
SOURCE = "三种世家：一千五百年的动力学｜E5《秦到宋的一千五百年》｜台词与口径见 docs/E5-brief.md"
FOOTER = "隔验｜三种世家：一千五百年的动力学｜E5"
PAPER = "隔验：粗码与裂图之间的那一层"
CITE = "据李毅芃《%s》v3.4（2026-12-10）" % PAPER
SRC = "本文 §7.7 第五阶段／§7.4／§7.5／§6.6／§13.1｜cases.csv 581 年后 17 例"


def Ti(t, x=0.0, y=0.0, size=92):
    return {"k": "title", "t": t, "x": x, "y": y, "size": size}


def Su(t, x=0.0, y=0.24, size=44):
    return {"k": "sub", "t": t, "x": x, "y": y, "size": size}


def Tx(t, x=0.0, y=0.16, size=46):
    return {"k": "text", "t": t, "x": x, "y": y, "size": size}


def Nu(t, x, y, size=84, c="ink"):
    return {"k": "num", "t": t, "x": x, "y": y, "size": size, "c": c}


def Bd(t, y, c, w=0.34, h=0.05, x=0.0, frm=None, brk=None):
    e = {"k": "band", "t": t, "x": x, "y": y, "w": w, "c": c, "h": h}
    if frm is not None:
        e["frm"] = frm
    if brk is not None:
        e["brk"] = brk
    return e


# ── 台词表：tag 用来给时间轴标记定位；opts 可带 year / breathe / key / interrupt ──
A = [
    ("kaihuang", "A", "五百八十一年。外戚受禅，国号改成隋。",
     [Nu("581", 0.0, 0.1, 96), Su("关陇禅代｜军府受禅", y=0.34)], {"year": 581}),
    ("", "B", "受禅的不是一家门第，是一个军府。八柱国、十二大将军，兵力自己验自己。",
     [Ti("军府自己验", size=84), Su("八柱国、十二大将军")], {}),
    ("", "A", "兵力怎么自己验？", [Su("怎么自己验", y=0.18)], {}),
    ("", "B", "打赢就是验过。军府里谁带多少兵、能不能打，看战绩，不看谱牒。",
     [Ti("看战绩", size=88), Su("不看谱牒")], {}),
    ("", "A", "那谱牒呢？", [Su("那谱牒呢", y=0.18)], {}),
    ("", "B", "谱牒还在，可它不再决定谁能带兵。关陇的兵，认的是军府，不是郡望。",
     [Ti("谱牒还在", size=86), Su("认军府，不认郡望")], {}),
    ("", "A", "所以哪一样被留在外面了？", [Su("哪一样留在外面", y=0.18)], {}),
    ("", "B", "解释权那一样。军府要的是能打的，不是能注经的。",
     [Tx("军府要能打的", y=0.16, size=48), Su("不是能注经的", y=0.32, size=48)], {}),
    ("", "A", "注经的人去哪了？", [Su("注经的人去哪", y=0.18)], {}),
    ("", "B", "还在。名望还在，接口没了。",
     [Ti("名望还在，接口没了", size=86), Su("甲类被留在外面")],
     {"key": True, "breathe": "still"}),
    ("", "A", "接口没了，是什么意思？", [Su("接口没了是什么意思", y=0.18)], {}),
    ("", "B", "就是没有人再拿他的注，去定谁有资格。注还是注，只是不当门票了。",
     [Tx("注还是注", y=0.16, size=48), Su("不当门票了", y=0.32, size=48)], {}),
    ("", "A", "接口一没，门第靠什么活？", [Su("靠什么活", y=0.18)], {}),
    ("", "B", "靠收租。收租不用验人，可它也不再管人。",
     [Ti("收租不用验人", size=86), Su("也不再管人")], {}),
    ("", "A", "这就是博物馆化？", [Su("这就是博物馆化", y=0.18)], {}),
    ("", "B", "是。摆在架上，看得见，拿不下来用。",
     [Ti("看得见，用不上", size=86), Su("博物馆化的意思")], {}),
    ("", "A", "可经学后来又起来了？", [Su("经学又起来了", y=0.18)], {}),
    ("", "B", "起来了，换了用法：不当门票，当公器。朝廷修史、定律、定经本，都要人校；校的人多，就能互检。",
     [Ti("不当门票，当公器", size=82), Su("校的人多，就能互检")], {}),
    ("weizheng", "A", "六百三十六年。魏征死。",
     [Nu("636", 0.0, 0.1, 96), Su("谏议与修史｜多源互检", y=0.34)], {"year": 636}),
    ("", "B", "魏征做两件事：谏，和修史。两件都不是一个人说了算。",
     [Ti("不是一个人说了算", size=80), Su("谏，和修史")], {}),
    ("", "A", "谏，怎么不是一个人说了算？", [Su("谏怎么不是一人定", y=0.18)], {}),
    ("", "B", "谏要留档。说对了记下来，说错了也记下来，后人能翻。",
     [Ti("谏要留档", size=86), Su("对错都记，后人能翻")], {}),
    ("", "A", "修史呢？", [Su("修史呢", y=0.18)], {}),
    ("", "B", "一部史，几个人分写，互相驳。写错一句，别人手里的本子对不上。",
     [Ti("几个人分写，互相驳", size=78), Su("本子对不上")], {}),
    ("", "A", "所以这是异源？", [Su("所以这是异源", y=0.18)], {}),
    ("", "B", "是异源。验的人，不是写的人。",
     [Ti("验的人不是写的人", size=84), Su("异源的定义")], {}),
    ("fangxuanling", "A", "六百四十年。房玄龄监修五代史，定律令。",
     [Nu("640", 0.0, 0.1, 96), Su("多官共校", y=0.34)], {"year": 640}),
    ("", "B", "五代史是五部史，修的人分几摊；律令逐条有人核。",
     [Ti("分几摊，逐条核", size=80), Su("五代史与律令")], {}),
    ("", "A", "一个人能不能全定？", [Su("能不能全定", y=0.18)], {}),
    ("", "B", "不能。他不通读全本，也签不了全本。",
     [Ti("签不了全本", size=88), Su("也不通读全本")], {}),
    ("", "A", "这是甲类的高光？", [Su("甲类的高光", y=0.18)], {}),
    ("", "B", "是甲类最后一段高光。解释权还在，可从门第手里，挪到了官署的案上。",
     [Tx("解释权还在", y=0.16, size=46), Su("从门第挪到官署", y=0.32, size=46)],
     {"breathe": "still"}),
    ("", "A", "挪到案上，还是解释权？", [Su("挪到案上还算吗", y=0.18)], {}),
    ("", "B", "算。可解释权一旦上了案，就得几个人一起解释。",
     [Ti("几个人一起解释", size=82), Su("上了案就得共解")], {}),
    ("yanshigu", "A", "六百四十一年。颜师古定五经定本。",
     [Nu("641", 0.0, 0.1, 96), Su("五经定本｜多本互校", y=0.34)], {"year": 641}),
    ("", "B", "五经传了几百年，本子不一样。定本是把几个本子摆在一起，取一个站得住的。",
     [Ti("取一个站得住的", size=80), Su("几个本子摆在一起")], {"extra": 0.30}),
    ("", "A", "凭什么站住？", [Su("凭什么站住", y=0.18)], {}),
    ("", "B", "凭别的本子驳不倒。驳得倒，就换。",
     [Ti("驳不倒才站住", size=86), Su("驳得倒就换")], {}),
    ("", "A", "这是甲类最硬的一次？", [Su("最硬的一次", y=0.18)], {}),
    ("", "B", "是最硬的一次，也是最后一次由门第的人领着头做。",
     [Ti("最后一次领头", size=88), Su("最硬，也是最后")], {}),
    ("", "A", "为什么是最后一次？", [Su("为什么是最后", y=0.18)], {}),
    ("", "B", "因为定本这件事，从此归官署，不归家学。",
     [Tx("归官署", y=0.16, size=48), Su("不归家学", y=0.32, size=48)], {}),
    ("zhangsun", "A", "六百五十三年。长孙无忌修律疏。",
     [Nu("653", 0.0, 0.1, 96), Su("律疏｜条文可互检", y=0.34)], {"year": 653}),
    ("", "B", "律疏是把律文一句一句解释清楚。解释也成文，成文就能被驳。",
     [Ti("解释成文，就能被驳", size=78), Su("律文逐句解释")], {}),
    ("", "A", "解释成文，有什么不一样？", [Su("成文有什么不一样", y=0.18)], {}),
    ("", "B", "口头的解释，随人走；成文的解释，随案走。",
     [Tx("口头的 随人走", y=0.16, size=48), Su("成文的 随案走", y=0.32, size=48)], {}),
    ("", "A", "所以甲类转进律学了？", [Su("转进律学", y=0.18)], {}),
    ("", "B", "转了。经学的位置，被律学接了。解释权还在，载体换了。",
     [Ti("载体换了", size=88), Su("经学的位置被律学接")], {}),
    ("", "A", "这算合流吗？", [Su("这算合流吗", y=0.18)], {}),
    ("", "B", "算第一层：文治这一层，两个异源型先合在一起。",
     [Ti("文治这一层先合", size=80), Su("合流的第一层")], {}),
    ("", "A", "两个？哪两个？", [Su("哪两个", y=0.18)], {}),
    ("", "B", "军府，和官署。一个验战功，一个验条文。",
     [Bd("军府 验战功", 0.16, "b", w=0.34), Bd("官署 验条文", 0.30, "c", w=0.34),
      Su("一个验战功，一个验条文")], {}),
    ("", "A", "那门第的甲类呢？", [Su("甲类呢", y=0.18)], {}),
    ("", "B", "甲类被留在外面。它贡献了人，没贡献接口。",
     [Ti("贡献了人，没贡献接口", size=78), Su("甲类留在外面")], {}),
    ("", "A", "甲类的接口一断，门第自己变成什么样？", [Su("门第变成什么样", y=0.18)], {}),
    ("", "B", "两个样子。还管事的，叫在线控制型；只剩收租的，叫绝热寄生型。",
     [Bd("在线控制型", 0.16, "b", w=0.42, frm=0.0),
      Bd("绝热寄生型", 0.16, "c", w=0.42, frm=0.0),
      Su("管事＝在线／只收租＝绝热")], {}),
    ("", "A", "所以合流的是两个异源型，不是三个接口？", [Su("不是三个接口", y=0.18)], {}),
    ("", "B", "合流的是两个异源型，不是三个接口。",
     [Ti("合流的是两个异源型，不是三个接口", size=74), Su("第一幕收束")],
     {"key": True, "breathe": "still"}),
    ("", "A", "三个接口，是哪三个？", [Su("三个接口是哪三个", y=0.18)], {}),
    ("", "B", "解释权、暴力、簿书。合流只合了后两个的验法，第一个被搁下了。",
     [Tx("解释权 暴力 簿书", y=0.16, size=46), Su("第一个被搁下", y=0.32, size=46)],
     {"breathe": "still"}),
    ("", "A", "搁下，是暂时的吗？", [Su("搁下是暂时的吗", y=0.18)], {}),
    ("", "B", "不是。搁下之后，它再没回到门口。",
     [Ti("再没回到门口", size=88), Su("不是暂时的")], {"breathe": "blank"}),
]

B = [
    ("dianshi", "A", "六百九十年。武则天开殿试，置酷吏。",
     [Nu("690", 0.0, 0.1, 96), Su("殿试｜验外化而样本同源", y=0.34)],
     {"year": 690, "interrupt": {"scales": [1.0, 1.6, 2.6], "jumps": [0.0, 1.7, 3.4],
                                 "hold_frames": 14, "last_hold": 60, "pulse": [0.55, 2],
                                 "origin": [0.35, 0.45]}}),
    ("", "B", "殿试是皇帝自己当面考。考的人从各地来，不都是门第的人。",
     [Ti("皇帝当面考", size=88), Su("考的人不都是门第")], {}),
    ("", "A", "这不是异源吗？", [Su("这不是异源吗", y=0.18)], {}),
    ("", "B", "看着像。可考官还是那一批。题目变了，判题的人没变。",
     [Ti("判题的人没变", size=86), Su("题目变了")], {}),
    ("", "A", "判题的人没变，为什么重要？", [Su("为什么重要", y=0.18)], {}),
    ("", "B", "因为样本还是同一批。同源型，验的还是自己人。",
     [Ti("样本还是同一批", size=84), Su("验的还是自己人")], {}),
    ("", "A", "酷吏和殿试，合起来算什么？", [Su("合起来算什么", y=0.18)], {}),
    ("", "B", "算外化：形式外化了，样本没换。酷吏用刑不用门第，可权还是皇帝给的。",
     [Ti("形式外化，样本没换", size=80), Su("外化不等于换人")], {}),
    ("linfu", "A", "七百三十六年。李林甫专相十九年。",
     [Nu("736", 0.0, 0.1, 96), Su("选官之验归一门", y=0.34)], {"year": 736}),
    ("", "B", "十九年里，选官这一件事，基本归他一个人。",
     [Ti("选官归一个人", size=86), Su("十九年")], {}),
    ("", "A", "一个人怎么选得过来？", [Su("怎么选得过来", y=0.18)], {}),
    ("", "B", "选不过来，就定规矩，让规矩替他选。可解释权在他手里，程序越细，他越能挑。",
     [Ti("程序越细越能挑", size=82), Su("解释权在他手里")], {}),
    ("", "A", "这就是同源型的毛病？", [Su("同源型的毛病", y=0.18)], {}),
    ("", "B", "是同源型的毛病：改题目，不改人。",
     [Ti("改题目，不改人", size=86), Su("同源型的毛病")], {}),
    ("guoziyi", "A", "七百五十七年。郭子仪在朔方自立。",
     [Nu("757", 0.0, 0.1, 96), Su("朔方军自立｜战功自验", y=0.34)], {"year": 757}),
    ("", "B", "安史打到第二年，朔方军自己站住了。谁带的兵，谁说了算。",
     [Ti("谁带兵，谁说了算", size=80), Su("朔方自己站住")], {}),
    ("", "A", "这不是又回到异源？", [Su("又回到异源", y=0.18)], {}),
    ("", "B", "是推回异源。战功自己验，不用别人批。",
     [Ti("战功自己验", size=88), Su("推回异源")], {}),
    ("", "A", "那安史之乱改了接口吗？", [Su("改了接口吗", y=0.18)], {}),
    ("", "B", "没改。它把验的样本推回异源，接口本身还是那个接口。",
     [Tx("样本推回异源", y=0.16, size=46), Su("接口还是那个接口", y=0.32, size=46)], {}),
    ("", "A", "接口没变，变的是什么？", [Su("变的是什么", y=0.18)], {}),
    ("", "B", "变的是谁在里面说话。军府的人，重新坐回桌边。",
     [Ti("重新坐回桌边", size=86), Su("军府的人回来了")], {}),
    ("", "A", "所以乱世不是相变？", [Su("乱世不是相变", y=0.18)], {}),
    ("", "B", "不是相变，是加固。异源型被战功加固了一遍，兵在谁手里，谁的话就算数。",
     [Ti("是加固不是相变", size=80), Su("被战功加固一遍")], {}),
    ("yangyan", "A", "七百八十年。杨炎行两税法。",
     [Nu("780", 0.0, 0.1, 96), Su("税册外化｜同源型的唐型", y=0.34)], {"year": 780}),
    ("", "B", "两税法把按丁收，改成按资产收。资产要估，估要册子。",
     [Ti("按资产收", size=88), Su("估要册子")], {}),
    ("", "A", "册子外化了？", [Su("册子外化了", y=0.18)], {}),
    ("", "B", "外化了。可估资产的人，还是官府里那一批。",
     [Ti("估的人还是那一批", size=80), Su("外化了")], {}),
    ("", "A", "所以这是同源？", [Su("这是同源", y=0.18)], {}),
    ("", "B", "同源。税册换了算法，没换验的人。",
     [Ti("换了算法，没换人", size=80), Su("同源型的唐型"),
      Bd("税册 记产", 0.40, "b", w=0.46, frm=0.0)], {}),
    ("", "A", "这跟第四集的簿书，一样吗？", [Su("跟第四集一样吗", y=0.18)], {}),
    ("", "B", "同一条线。第四集讲册子怎么记人，这里讲册子怎么记产。",
     [Tx("第四集 记人", y=0.16, size=46), Su("这一集 记产", y=0.32, size=46)], {}),
    ("", "A", "记产之后，门第还在吗？", [Su("门第还在吗", y=0.18)], {}),
    ("", "B", "还在，可它不再靠田。田税一外化，田就不再是门第的私产。",
     [Ti("田不再是私产", size=84), Su("不再靠田")], {}),
    ("duyou", "A", "八百零一年。杜佑成《通典》。",
     [Nu("801", 0.0, 0.1, 96), Su("通典｜众源可互检", y=0.34)], {"year": 801}),
    ("", "B", "《通典》把历代制度从头理一遍，理的是条文，不是一家之说。",
     [Ti("理条文，不理家说", size=78), Su("历代制度理一遍")], {}),
    ("", "A", "一个人能理完？", [Su("一个人能理完", y=0.18)], {}),
    ("", "B", "理不完。他用了三十年，借了几十家的书，错一处别人能查出来。",
     [Ti("错一处别人能查", size=78), Su("三十年，几十家书")], {}),
    ("", "A", "所以这是异源？", [Su("这是异源", y=0.18)], {}),
    ("", "B", "异源。书在，谁都能对。对不上，就得改。",
     [Ti("谁都能对", size=88), Su("对不上就得改")], {}),
    ("", "A", "一个宰相写书，算什么？", [Su("宰相写书算什么", y=0.18)], {}),
    ("", "B", "算文治那一层，又一次多源互检。跟颜师古定本隔一百六十年，手法没变：把解释摆到明面上，让明面上的人互相驳。",
     [Ti("同一个手法", size=82), Su("把解释摆到明面上")], {"extra": 0.20}),
    ("", "A", "这十七例看下来，异源同源各多少？", [Su("异源同源各多少", y=0.18)], {}),
    ("", "B", "异源十一，同源六。异源在两头，同源在中段。",
     [Bd("异源 11", 0.16, "b", w=0.44, frm=0.0), Bd("同源 6", 0.30, "c", w=0.24, frm=0.0),
      Su("异源在两头，同源在中段")], {"breathe": "still"}),
    ("", "A", "那第二幕，到底改了什么？", [Su("第二幕改了什么", y=0.18)], {}),
    ("", "B", "第一幕说合流。第二幕说：合流之后，验的样本还是同一批人。",
     [Tx("第一幕 合流", y=0.16, size=46), Su("第二幕 样本还是同一批", y=0.32, size=46)],
     {"breathe": "still"}),
    ("", "A", "所以科举换的是考官，不是题目？", [Su("换考官还是换题目", y=0.18)], {}),
    ("", "B", "科举换的是考官，不是题目。",
     [Ti("科举换的是考官，不是题目", size=80), Su("第二幕收束")],
     {"key": True, "breathe": "still"}),
    ("", "A", "题目没换，为什么还叫外化？", [Su("为什么还叫外化", y=0.18)], {}),
    ("", "B", "因为答题的人变了。可判题的人没变，样本就还是同源。",
     [Ti("答题的人变了", size=86), Su("判题的人没变")], {}),
    ("", "A", "样本同源，会怎么样？", [Su("样本同源会怎样", y=0.18)], {}),
    ("", "B", "会自己加固自己。越考越像，越像越难改。",
     [Ti("越考越像", size=88), Su("自己加固自己")], {"breathe": "blank"}),
]

C = [
    ("niuzhen", "A", "八百三十年。牛僧孺入相，党争起。",
     [Nu("830", 0.0, 0.1, 96), Su("牛李党争｜同门相验", y=0.34)], {"year": 830}),
    ("", "B", "牛李两党，争了四十年。争的是选官的名额。",
     [Ti("争的是名额", size=88), Su("争了四十年")], {}),
    ("", "A", "两党不都是门第？", [Su("不都是门第吗", y=0.18)], {}),
    ("", "B", "都是。所以这是同门相验：你验我，我验你，验的都是自己人。",
     [Ti("同门相验", size=88), Su("验的都是自己人")], {}),
    ("", "A", "同门相验，会验出什么？", [Su("会验出什么", y=0.18)], {}),
    ("", "B", "验出谁更会做官，验不出谁更有资格。",
     [Tx("验出谁更会做官", y=0.16, size=46), Su("验不出谁有资格", y=0.32, size=46)], {}),
    ("deyu", "A", "八百四十年。李德裕自领选事。",
     [Nu("840", 0.0, 0.1, 96), Su("党争中自领选事", y=0.34)], {"year": 840}),
    ("", "B", "宰相自己领选，把选官从吏部挪到自己案上。",
     [Ti("选官挪到自己案上", size=82), Su("从吏部到宰相案")], {}),
    ("", "A", "这算什么？", [Su("这算什么", y=0.18)], {}),
    ("", "B", "同门相验的极致：验的人、被验的人，同出一个圈子。",
     [Ti("同出一个圈子", size=84), Su("验的人与被验的人")], {}),
    ("", "A", "换的是人，还是接口？", [Su("换人还是换接口", y=0.18)], {}),
    ("", "B", "换的是人，不是接口。接口一直在门第手里。",
     [Ti("换人，不换接口", size=84), Su("接口一直在门第手里")], {}),
    ("huangchao", "A", "八百八十年。黄巢入长安。",
     [Nu("880", 0.0, 0.1, 96), Su("流民起兵｜验随军势", y=0.34)], {"year": 880}),
    ("", "B", "流民起兵，谁跟着走，谁说了算。验的是军势，不是谱牒。",
     [Ti("验军势，不验谱牒", size=80), Su("谁跟着走谁说了算")], {}),
    ("", "A", "谱牒不管用了？", [Su("谱牒不管用了", y=0.18)], {}),
    ("", "B", "不管用了。兵不看你祖上是谁，看你今天能不能带人冲进去。",
     [Ti("看今天能不能带人", size=80), Su("不看你祖上是谁")], {}),
    ("", "A", "军势怎么验？", [Su("军势怎么验", y=0.18)], {}),
    ("", "B", "打下来就验过，打不下来就散。跟军府一样，只看结果。",
     [Ti("只看结果", size=88), Su("打下来就验过")], {}),
    ("", "A", "门第就这样没了？", [Su("就这样没了", y=0.18)], {}),
    ("", "B", "没有。黄巢只是把样本推回异源；接口的换手，还在后面。",
     [Ti("样本推回异源", size=84), Su("换手还在后面")], {}),
    ("", "A", "黄巢之后，还有门第吗？", [Su("还有门第吗", y=0.18)], {}),
    ("", "B", "有，但没有一个门第能再单独定资格。",
     [Ti("不能再单独定资格", size=82), Su("门第还在")], {}),
    ("keyong", "A", "八百九十年。李克用据河东。",
     [Nu("890", 0.0, 0.1, 96), Su("河东军府｜兵为私属", y=0.34)], {"year": 890}),
    ("", "B", "河东军府，兵是将的私属。谁发饷，谁验。",
     [Ti("谁发饷，谁验", size=86), Su("兵是将的私属")], {}),
    ("", "A", "私属跟军府差在哪？", [Su("私属跟军府差在哪", y=0.18)], {}),
    ("", "B", "军府是朝廷的编制，私属是将军的家底。家底自己养，就自己验。",
     [Ti("家底自己养", size=84), Su("编制与家底的区别")], {}),
    ("", "A", "这算异源？", [Su("这算异源", y=0.18)], {}),
    ("", "B", "算。样本是战功，饭碗是自家的兵。",
     [Tx("样本是战功", y=0.16, size=46), Su("饭碗是自家的兵", y=0.32, size=46)], {}),
    ("", "A", "兵是私属，朝廷还算什么？", [Su("朝廷还算什么", y=0.18)], {}),
    ("", "B", "朝廷还在，可它调不动这支兵。调不动，就验不了。",
     [Ti("调不动，就验不了", size=82), Su("朝廷还在")], {}),
    ("cunxu", "A", "九百二十三年。河东兵代梁。",
     [Nu("923", 0.0, 0.1, 96), Su("河东兵代梁｜军府成朝廷", y=0.34)], {"year": 923}),
    ("", "B", "军府打成了朝廷，验的还是战功。",
     [Ti("军府打成朝廷", size=84), Su("验的还是战功")], {}),
    ("", "A", "军府成了朝廷，接口变了吗？", [Su("接口变了吗", y=0.18)], {}),
    ("", "B", "没变。原来在军府里验，现在在朝廷里验，还是那一批人。",
     [Ti("还是那一批人", size=84), Su("换的是地方"),
      Bd("军府 → 朝廷", 0.40, "b", w=0.44, frm=0.0)], {}),
    ("", "A", "那门第呢？", [Su("那门第呢", y=0.18)], {}),
    ("", "B", "刀兵过处，谱牒没人再看。",
     [Ti("谱牒没人再看", size=86), Su("刀兵过处")], {}),
    ("guowei", "A", "九百五十一年。邺都兵变，郭威代汉。",
     [Nu("951", 0.0, 0.1, 96), Su("邺都兵变｜兵带进城", y=0.34)], {"year": 951}),
    ("", "B", "谁能把兵带进城，谁就坐那个位置。",
     [Ti("兵带进城就坐位", size=82), Su("邺都兵变代汉")], {}),
    ("", "A", "这还是异源？", [Su("这还是异源", y=0.18)], {}),
    ("", "B", "还是。验的是兵，不是血。",
     [Tx("验的是兵", y=0.16, size=48), Su("不是血", y=0.32, size=48)], {}),
    ("", "A", "五代为什么换得这么快？", [Su("为什么换得快", y=0.18)], {}),
    ("", "B", "验的门槛低：带得动兵就过，带不动就换人。",
     [Ti("带得动就过", size=86), Su("门槛低")], {}),
    ("", "A", "门槛低，跟门第的退场有关系吗？", [Su("跟退场有关系吗", y=0.18)], {}),
    ("", "B", "有。门第的门槛一直很高，可高门槛的东西，没人再来验了。",
     [Ti("高门槛没人再来验", size=80), Su("门第门槛一直很高")], {}),
    ("chairong", "A", "九百五十五年。柴荣整军、均税。",
     [Nu("955", 0.0, 0.1, 96), Su("整军均税｜程序外化", y=0.34)], {"year": 955}),
    ("", "B", "整军是把兵收归朝廷，均税是把税按田亩摊平。两件都要册子。",
     [Ti("两件都要册子", size=84), Su("整军与均税")], {"extra": 0.20}),
    ("", "A", "册子一多，验的人是谁？", [Su("验的人是谁", y=0.18)], {}),
    ("", "B", "还是官府。程序外化了，样本没换。",
     [Ti("程序外化，样本没换", size=80), Su("还是官府")], {}),
    ("", "A", "所以这是同源？", [Su("所以这是同源", y=0.18)], {}),
    ("", "B", "同源。全系列最后一个实证节点，落在同源上。",
     [Ti("最后一个实证节点", size=82), Su("落在同源上")], {}),
    ("", "A", "最后一个，为什么是它？", [Su("为什么是它", y=0.18)], {}),
    ("", "B", "因为再往后，样本就出了窗口，宋以后只作边界。",
     [Ti("样本出了窗口", size=86), Su("宋以后只作边界")], {}),
    ("", "A", "整军整的是谁？", [Su("整军整的是谁", y=0.18)], {}),
    ("", "B", "私属的兵，收归朝廷的编制。兵还是那些兵，饷换了出处。",
     [Ti("饷换了出处", size=86), Su("兵还是那些兵")], {}),
    ("songmen", "A", "九百六十年。宋受禅。窗口到这里为止。",
     [Nu("960", 0.0, 0.1, 96), Su("宋受禅｜适用边界", y=0.34)], {"year": 960}),
    ("", "B", "有效窗口止于五代。宋以后只作一条边界，不举例。",
     [Ti("宋以后不举例", size=86), Su("有效窗口止于五代")], {}),
    ("", "A", "换位不换型，什么意思？", [Su("换位不换型", y=0.18)], {}),
    ("", "B", "守门的人换了，验法没换。旧介质的独立再生产能力下降，不是三种介质消失。",
     [Ti("守门的人换了", size=84), Su("验法没换")], {"extra": 0.30}),
    ("", "A", "那门阀呢？", [Su("那门阀呢", y=0.18)], {}),
    ("", "B", "门阀不是被消灭，是换了守门人。",
     [Ti("换了守门人", size=92), Su("不是被消灭")], {"key": True, "breathe": "still"}),
    ("", "A", "换了守门人，它自己算哪一种？", [Su("算哪一种", y=0.18)], {}),
    ("", "B", "绝热寄生型。名望还在，收租还在，运转不归它了。",
     [Bd("在线控制型", 0.16, "b", w=0.44, brk=0.62), Su("断在这里：只剩收租")], {}),
    ("", "A", "还能回去吗？", [Su("还能回去吗", y=0.18)], {}),
    ("", "B", "回不去。接口不在了，收租不需要接口。",
     [Ti("回不去", size=92), Su("接口不在了")], {"breathe": "blank"}),
    ("", "A", "这一集，到这里收？", [Su("到这里收", y=0.18)], {}),
    ("", "B", "收。三种世家讲完，门在宋这边关上。",
     [Ti("门在宋这边关上", size=84), Su("三种世家讲完")], {"breathe": "blank"}),
    ("", "D", "本集音乐 Rest Now，作者 Eugenio Mininni，来自 Mixkit，免费商用。配音与混音参数见片目配置。",
     [Ti("三种世家", size=88), Su("E5《秦到宋的一千五百年》"),
      Su("Rest Now｜Eugenio Mininni｜Mixkit", y=0.38)],
     {"src": "片尾｜署名与授权", "min": 11.2}),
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
    """切成 ≤18 em、≤3 行，行首不落标点，不切西文词。"""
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


def beat_of(i, tag, spk, text, els, opts):
    n = len(text)
    extra = float(opts.get("extra") or 0) + (1.2 if spk == "C" else 0)
    sec = round(max(4.2, min(13.9, n / CPS + PAD + extra)), 2)
    caps = [text] if opts.get("key") else split_caps(text)
    b = {"id": "e5-%03d" % i, "sec": sec, "spk": spk,
         "src": opts.get("src") or SRC,
         "caps": caps, "voice": text, "els": els}
    for k in ("year", "breathe", "key", "interrupt"):
        if opts.get(k) is not None:
            b[k] = opts[k]
    if opts.get("min"):
        b["min_sec"] = float(opts["min"])
    b["els"] = lay(els, spk, b.get("key"), b.get("interrupt"))
    if tag:
        b["_tag"] = tag
    return b


LEAD = 0.08


def cache_speech(beats):
    """从 voice/_tmp 的缓存里读实测语音长度：刀长按实测走，不做 1.15x 拉伸。
    缓存文件名 = <刀 id>.<音色>.<rate>.<台词 md5 前 6 位>.mp3；按台词哈希认领，
    这样增删一刀导致后面刀号平移时，已有配音仍能对上（声音只跟台词与音色有关）。"""
    tmp = os.path.join(FILM, "voice", "_tmp")
    if not os.path.isdir(tmp):
        return {}
    have = {}
    for f in os.listdir(tmp):
        if f.endswith(".mp3"):
            have.setdefault(f.split(".")[-2], f)
    out = {}
    for b in beats:
        h = hashlib.md5(b["voice"].encode("utf-8")).hexdigest()[:6]
        f = have.get(h)
        if not f:
            continue
        p = os.path.join(tmp, f)
        r = subprocess.run(["ffprobe", "-v", "error", "-show_entries",
                            "format=duration", "-of", "csv=p=0", p],
                           capture_output=True, text=True)
        try:
            out[b["id"]] = float(r.stdout.strip())
        except ValueError:
            pass
    return out


def fit_sec(b, speech):
    """刀长 = 实测语音 + 刀尾留白；关键句多留一拍，年份刀给数字滚值留一点。
    min_sec 用于署名刀这类西文占比高、字数口径比语音长的刀（门禁按原始字数卡 5.6 字/秒）。"""
    margin = 0.45 + (1.0 if b.get("key") else 0.0) + (0.23 if b.get("year") else 0.0)
    lo = max(4.2, float(b.get("min_sec") or 4.2))
    return round(max(lo, min(13.9, speech + margin)), 2)


def declare_pauses(acts, meas=None):
    """刀尾静默 > 1.2 s 的刀声明为呼吸点（短问句后的停顿是本意，不是估偏）。"""
    meas = dict(meas or {})
    vj = os.path.join(FILM, "voice.json")
    if not meas and os.path.exists(vj):
        v = json.load(io.open(vj, encoding="utf-8"))
        meas = {L["beat"]: L.get("speech") for L in v.get("lines", [])}
    n = 0
    for a in acts:
        for b in a["beats"]:
            if b.get("breathe") or b.get("key"):
                continue
            sp = meas.get(b["id"]) or len(b["voice"]) / 4.23
            if b["sec"] - LEAD - sp > 1.2:
                b["breathe"] = "still"
                n += 1
    return n


def build():
    order = [("A", A), ("B", B), ("C", C)]
    acts, tags = [], {}
    i = 0
    for aid, rows in order:
        beats = []
        for row in rows:
            tag, spk, text, els, opts = row
            i += 1
            b = beat_of(i, tag, spk, text, els, opts)
            if tag:
                tags[tag] = b["id"]
            beats.append(b)
        acts.append({"id": aid, "title": {"A": "机制：两个异源型合流，甲类博物馆化",
                                          "B": "转折：程序外化，样本同源",
                                          "C": "边界：五代推回异源，宋以后换位不换型"}[aid],
                     "sec": round(sum(b["sec"] for b in beats), 2), "beats": beats})

    for a in acts:
        for b in a["beats"]:
            b.pop("_tag", None)

    meas = cache_speech([b for a in acts for b in a["beats"]])
    if meas:
        for a in acts:
            for b in a["beats"]:
                if b["id"] in meas:
                    b["sec"] = fit_sec(b, meas[b["id"]])
        print("刀长按实测语音落定 %d 刀" % len(meas))

    for a in acts:
        a["sec"] = round(sum(b["sec"] for b in a["beats"]), 2)
        for b in a["beats"]:
            b.pop("min_sec", None)

    declare_pauses(acts, meas)

    flat = [b for a in acts for b in a["beats"]]
    starts, t = [], 0.0
    for b in flat:
        starts.append(t)
        t += b["sec"]
    last, n = 0.0, len(flat)
    for i, b in enumerate(flat):
        if b.get("breathe"):
            last = starts[i]
            continue
        if i + 1 < n and starts[i + 1] - last <= 33:
            continue
        if starts[i] - last >= 24:
            b["breathe"] = "still"
            last = starts[i]

    marks = [{"year": 581, "label": "关陇禅代", "at": tags["kaihuang"]},
             {"year": 690, "label": "殿试", "at": tags["dianshi"]},
             {"year": 780, "label": "两税法", "at": tags["yangyan"]},
             {"year": 880, "label": "黄巢", "at": tags["huangchao"]},
             {"year": 955, "label": "柴荣", "at": tags["chairong"]}]

    meta = {
        "title": TITLE, "snapshot": SNAPSHOT, "source": SOURCE, "footer": FOOTER,
        "credit": {"paper": PAPER, "author": "李毅芃", "version": "v3.4",
                   "date": "2026-12-10", "series": "三种世家：一千五百年的动力学"},
        "credit_sec": 3.0,
        "playhead": True,
        "timeline": {"from": -221, "to": 1279, "marks": marks},
        "profile": {"cols": [], "rows": []},
        "check": {
            "acts": 3, "total_sec": [820, 980], "beats_min": 150, "beat_sec": [4.0, 14.0],
            "voice_chars": [3000, 4300],
            "required_phrases": ["合流的是两个异源型，不是三个接口", "科举换的是考官，不是题目",
                                 "门阀不是被消灭，是换了守门人"],
            "key_count": 4, "interrupt_at": tags["dianshi"],
            "interrupt_scales": [1.0, 1.6, 2.6], "timeline": [-221, 1279],
            "title_contains": "一千五百年",
            "credits": ["Eugenio Mininni", "Mixkit", "配音"],
            "credit_bgm": ["Eugenio Mininni", "Mixkit"],
            "special": {tags["dianshi"]: {"text": ["殿试"]}},
        },
        "sources": [
            "本文 §7.7 第五阶段／§7.4／§7.5／§6.6／§13.1｜cases.csv 581 年后 17 例",
            "本文 §2／§3.2（三种介质与现行三档）",
            "BGM：Eugenio Mininni — Rest Now｜Mixkit Stock Music Free License",
        ],
        "note": "stage 2 由 docs/_build_shots.py 生成：台词逐 turn 来自 docs/E5-brief.md；"
                "每刀带 spk（A 问／B 答／C 读原文／D 旁白），配音按声部取音色，见 film.json voice_plan；"
                "profile 只作三行字幕上移 28px 的标记，本片无剖面图。",
    }
    meta["check"]["credit_paper"] = "李毅芃《%s》" % PAPER
    acts[-1]["beats"][-1]["src"] = (acts[-1]["beats"][-1].get("src") or SOURCE) + "｜" + CITE
    return {"meta": meta, "acts": acts}


def main():
    d = build()
    beats = [b for a in d["acts"] for b in a["beats"]]
    total = sum(b["sec"] for b in beats)
    chars = sum(len(b["voice"]) for b in beats)
    share = {}
    for b in beats:
        share[b["spk"]] = share.get(b["spk"], 0) + len(b["voice"])
    out = os.path.join(FILM, "shots.json")
    io.open(out, "w", encoding="utf-8", newline="\n").write(
        json.dumps(d, ensure_ascii=False, indent=1))
    print("%d 刀｜%.1f s｜%d 字｜呼吸 %d｜%s" % (len(beats), total, chars,
          sum(1 for b in beats if b.get("breathe")),
          "  ".join("%s %.0f%%" % (k, v / chars * 100) for k, v in sorted(share.items()))))
    print("写出", out)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())