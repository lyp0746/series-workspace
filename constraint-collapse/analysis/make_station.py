#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""生成工作台 assets/constraint-collapse-station.html：单文件、零外部请求。

版式对齐系列外壳（mind-forks station）：顶栏 54px、--ink/--alt 变量、无衬线、
三栏全屏（rail / stage / drawer）、overflow hidden；四色只作强调。

交互：真 4D 旋转（六个旋转平面，四轴同时参与后再投影）、悬停细节卡、
开关折叠动画、缩放平移、参数点轨迹、案例叠加、移动端手势；打印回退图为图 9.3。
数据：data/cases.csv（34 行）＋ 35 章人物账；十六格树与 analysis/classify.py 同源。
用法：python analysis/make_station.py
"""
import csv
import json
import os
import re

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SRC = os.path.join(ROOT, "source")
OUT = os.path.join(ROOT, "assets", "constraint-collapse-station.html")

PPL = [
 ("1", "波义耳／胡克", "1660", "牛津／皇家学会", "真空罩里的鸟", "S0", "B"),
 ("2", "开尔文", "1883", "格拉斯哥", "单位即定价权", "S1", "A"),
 ("3", "玻尔兹曼", "1877", "格拉茨", "熵是组合数", "S0", "B"),
 ("4", "布罗代尔", "1949", "法兰西学院", "三层时间", "层图", "B"),
 ("5", "埃尔朗", "1917", "哥本哈根电话", "排队公式", "S1", "A"),
 ("6", "默顿", "1948", "哥伦比亚", "自我实现的预言", "S3", "B"),
 ("7", "沃尔德", "1943", "哥伦比亚 SRG", "序贯检验", "S2", "A"),
 ("8", "廷伯根", "1930", "荷兰经济学院", "蛛网模型", "S4a", "B"),
 ("9", "高尔顿", "1886", "伦敦大学学院", "向均值回归", "S2", "B"),
 ("10", "库恩", "1962", "伯克利", "范式", "S5", "B"),
 ("11", "贝尔／格雷", "1876", "美国专利局", "先递者得", "S3", "B"),
 ("12", "阿罗", "1951", "斯坦福", "议程换序", "S3", "A"),
 ("13", "西蒙", "1962", "卡内基梅隆", "近似可分解", "层图", "B"),
 ("14", "科斯", "1960", "弗吉尼亚", "社会成本", "S4b", "A"),
 ("15", "奥斯特罗姆", "1990", "印第安纳", "公共池塘", "S4b", "A"),
 ("16", "香农", "1937", "MIT", "开关代数", "算子", "A"),
 ("17", "伽罗瓦", "1832", "巴黎", "轨道", "代数", "A"),
 ("18", "门捷列夫", "1869", "圣彼得堡", "留空位", "划分", "A"),
 ("19", "珀尔", "2000", "UCLA", "因果三级", "S2", "A"),
 ("20", "洛伦兹", "1963", "MIT", "三行方程", "图外", "B"),
 ("21", "谢林", "1971", "哈佛", "临界点", "S4a", "B"),
 ("22", "舍弗", "2009", "瓦赫宁根", "临界慢化", "S4a", "B"),
 ("23", "大卫", "1985", "斯坦福", "QWERTY", "S4b", "B"),
 ("24", "玛格丽丝", "1967", "波士顿大学", "内共生", "S6", "A"),
 ("25", "拉卡托斯", "1978", "LSE", "保护带", "S4b", "B"),
 ("26", "格布鲁", "2020", "谷歌伦理 AI", "模型边界", "S3", "A"),
 ("27", "帕里泽", "2011", "MoveOn", "过滤泡", "S3", "B"),
 ("28", "福雷斯特", "1958", "MIT", "牛鞭效应", "S1", "A"),
 ("29", "权道亨", "2022", "Terraform", "脱锚", "S4b", "B"),
 ("30", "奥伯迈耶", "2019", "伯克利", "代理变量", "S2", "A"),
 ("31", "高容", "2009", "WHO", "手术清单", "S2", "A"),
 ("32", "波普尔", "1934", "LSE", "可证伪", "判据", "A"),
 ("33", "米德", "1928", "哥伦比亚", "萨摩亚", "S5", "B"),
 ("34", "索卡尔", "1996", "NYU", "恶作剧", "边界", "A"),
 ("35", "CAST 试验组", "1989", "NHLBI", "提前中止", "S2", "A"),
]


def chapters(keys, files):
    cnt = {n: sum(t.count(k) for k in keys) for n, t in files.items()}
    top = [n for n, c in sorted(cnt.items(), key=lambda x: (-x[1], x[0])) if c > 0][:3]
    return "、".join(map(str, sorted(top)))


def load_cases():
    rows = list(csv.DictReader(open(os.path.join(ROOT, "data", "cases.csv"), encoding="utf-8-sig")))
    aliases = {re.sub(r"（.*?）", "", k).strip(): v for k, v in
               json.load(open(os.path.join(ROOT, "data", "case_aliases.json"), encoding="utf-8")).items()}
    files = {int(re.findall(r"\d+", f)[0]): open(os.path.join(SRC, f), encoding="utf-8").read()
             for f in os.listdir(SRC) if re.fullmatch(r"ch\d+\.html", f)}
    out = []
    for r in rows:
        base = re.sub(r"（.*?）", "", r["案例"]).split("/")[0].strip()
        keys = [base] + aliases.get(base, [])
        z = re.match(r"(S\d[ab]?|B1|B2)", r["区"])
        out.append({"n": base, "z": z.group(1) if z else ("L=1" if r["区"].startswith("L=1") else "N/A"),
                    "ch": chapters(keys, files), "g": r.get("等级", "")[:10],
                    "sig": r.get("签名", "")[:90], "fail": r.get("反例", "")[:90],
                    "src": r.get("来源", "")[:60]})
    return out


def load_chapters():
    p = json.load(open(os.path.join(SRC, "parts.json"), encoding="utf-8"))
    out = []
    for part in p:
        for c in part["chapters"]:
            out.append({"n": int(c["no"]), "t": re.sub(r"^第\d+章[　 ]*", "", c["title"]),
                        "part": re.sub(r"^第.部分[　 ]*", "", part["part"])})
    return out


HTML = """<!doctype html><html lang="zh-CN"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1,viewport-fit=cover">
<title>真空球 · 工作台</title>
<style>
:root{--ink:#1a1a1a;--alt:#b8862f;--verm:#9c2b1f;--cyan:#2e86ab;--line:#e2dccd;--paper:#fbfaf7;--wash:#faf8f3;--muted:#6b6255;--ok:#1f7a4d;--bad:#c94f4f;--drawer:400px}
*{box-sizing:border-box}
html,body{height:100%;max-width:100%;overflow:hidden}
body{margin:0;background:var(--paper);color:#22201c;font:15px/1.7 "Noto Sans SC","Microsoft YaHei",system-ui,sans-serif}
a{color:var(--ink)}
.top{display:flex;align-items:center;gap:12px;padding:8px 16px;border-bottom:1px solid var(--line);background:#fff;height:54px}
.top h1{font-size:16px;margin:0;white-space:nowrap;overflow:hidden;text-overflow:ellipsis;min-width:0;flex:0 1 auto}
.top .sub{font-size:12px;color:var(--muted);white-space:nowrap;overflow:hidden;text-overflow:ellipsis;min-width:0;flex:0 1 auto}
.seg{display:flex;border:1px solid var(--line);border-radius:999px;overflow:hidden;background:var(--wash)}
.seg button{border:0;background:transparent;padding:6px 13px;font:inherit;font-size:13px;cursor:pointer;color:#4a463d}
.seg button.on{background:var(--ink);color:#fff}
.sp{flex:1}
.btn{border:1px solid var(--ink);background:var(--ink);color:#fff;border-radius:999px;padding:6px 13px;font:inherit;font-size:12.5px;cursor:pointer}
.btn.g{background:#fff;color:var(--ink)}
.btn.s{background:var(--wash);color:#4a463d;border-color:var(--line);font-size:12px;padding:5px 10px}
.main{width:100%;display:grid;grid-template-columns:230px minmax(0,1fr) 5px var(--drawer);height:calc(100% - 54px);overflow:hidden}
.rail{overflow:auto;min-width:0;border-right:1px solid var(--line);padding:10px 8px 40px 12px;background:#fff}
.rail .part{font-size:11px;color:var(--alt);letter-spacing:.08em;margin:12px 0 3px}
.rail a{display:block;padding:4px 8px;border-radius:8px;text-decoration:none;font-size:12.8px;color:#3b3830;line-height:1.4;cursor:pointer}
.rail a:hover{background:#f1ece1}
.rail a.on{background:#eef2f7;color:var(--ink);font-weight:600}
.rail .ppl{border-top:1px dashed var(--line);margin-top:10px;padding-top:6px}
.stage{overflow:auto;min-width:0;max-width:100%;padding:16px 30px 80px;scroll-behavior:smooth;overflow-wrap:anywhere;word-break:break-word;position:relative}
.stage h2{font-size:20px;margin:.1em 0 .4em;color:var(--ink)}
.stage h3{font-size:15.5px;margin:1.2em 0 .4em;color:#2b4b6a}
.stage p{margin:.6em 0}
.stage table{border-collapse:collapse;width:100%;max-width:100%;margin:.8em 0;font-size:12.5px}
.stage th,.stage td{border:1px solid var(--line);padding:4px 7px;text-align:left;vertical-align:top}
.stage th{background:var(--wash)}
.stage .box{background:#fff;border:1px solid var(--line);border-radius:10px;padding:8px 12px;margin:.8em 0}
.stage .cap{font-size:12px;color:var(--muted)}
.tabs{display:flex;gap:6px;flex-wrap:wrap;margin:2px 0 8px}
.tabs button{border:1px solid var(--line);background:var(--wash);border-radius:999px;padding:4px 11px;font:inherit;font-size:12.5px;cursor:pointer;color:#4a463d}
.tabs button.on{background:var(--ink);color:#fff;border-color:var(--ink)}
.panel{display:none}.panel.on{display:block}
.mapwrap{position:relative;background:#fff;border:1px solid var(--line);border-radius:12px;overflow:hidden}
#cube{display:block;width:100%;height:auto;touch-action:none;cursor:grab}
#cube.drag{cursor:grabbing}
.ctl{display:flex;gap:12px;flex-wrap:wrap;align-items:center;margin:9px 0;font-size:13px}
.ctl label{display:flex;gap:6px;align-items:center}
.counts{font-size:12.5px;color:#333;background:var(--wash);border-left:3px solid var(--alt);padding:6px 10px;margin:8px 0}
.counts.bad{border-left-color:var(--bad);color:var(--bad)}
.sliders{display:grid;grid-template-columns:96px 1fr 52px;gap:6px 10px;align-items:center;font-size:13px;max-width:660px}
input[type=range]{width:100%;accent-color:var(--alt)}
#zoneout{font-size:14.5px;margin:10px 0;padding:8px 12px;border:1px solid var(--line);border-radius:8px;background:#fff}
#why{font-size:12.5px;color:#444;margin:6px 0 0 18px}
#why li{margin:2px 0}
.row{display:grid;grid-template-columns:minmax(120px,1fr) 60px 90px;gap:8px;align-items:center;border-bottom:1px solid #eee;padding:5px 2px;font-size:12.8px;cursor:pointer}
.row:hover{background:#f7f5ee}
.row b{font-weight:600;overflow:hidden;text-overflow:ellipsis;white-space:nowrap}
.row .z{color:var(--verm)}
.drawer{min-width:0;border-left:1px solid var(--line);background:#fff;display:flex;flex-direction:column}
.dtabs{display:flex;gap:6px;padding:8px 12px;border-bottom:1px solid var(--line);background:#fff;position:sticky;top:0;flex-wrap:wrap}
.dtabs button{border:1px solid var(--line);background:var(--wash);border-radius:999px;padding:5px 11px;font:inherit;font-size:12px;cursor:pointer;color:#4a463d}
.dtabs button.on{background:var(--ink);color:#fff;border-color:var(--ink)}
.dbody{overflow:auto;padding:12px 14px 40px;flex:1;font-size:13px}
.dbody h4{margin:2px 0 6px;font-size:14.5px;color:var(--ink)}
.dbody p{margin:.45em 0}
.dbody .k{color:var(--muted)}
.card{border:1px solid var(--line);border-radius:10px;padding:10px 12px;margin:8px 0;background:var(--wash)}
.card .z{color:var(--verm);font-weight:600}
.legend{display:flex;align-items:center;gap:8px;font-size:12px;margin:3px 0}
.sw{width:14px;height:14px;border:1px solid #555;display:inline-block;border-radius:2px}
.hover{position:fixed;z-index:40;pointer-events:none;background:#fff;border:1px solid var(--line);border-radius:8px;box-shadow:0 4px 18px rgba(0,0,0,.12);padding:7px 10px;font-size:12px;max-width:250px;display:none}
.hover b{color:var(--verm)}
.small{font-size:11.5px;color:var(--muted)}
.grab{height:100%;cursor:col-resize;background:var(--wash)}
#printfb{display:none}
@media (max-width:860px){
  .main{grid-template-columns:1fr;height:calc(100% - 54px)}
  .rail{display:none}
  .grab{display:none}
  .drawer{position:fixed;left:0;right:0;bottom:0;height:38%;border-left:0;border-top:1px solid var(--line);box-shadow:0 -6px 20px rgba(0,0,0,.08)}
  .stage{padding:12px 14px 42vh}
  .top{gap:6px;padding:6px 10px}
  .top .sub{display:none}
  .top h1{font-size:13px;max-width:58px;letter-spacing:0}
  .seg{flex:0 0 auto}
  .seg button{padding:3px 6px;font-size:11.5px}
  .top .btn{padding:4px 7px;font-size:11.5px}
  #auto{display:none}
  .stage h2{font-size:18px}
  .ctl{font-size:11.5px;gap:6px}
  .ctl label{white-space:normal}
}
@media print{
  body,html{overflow:visible;height:auto;background:#fff}
  .top,.rail,.stage,.drawer,.hover,.grab{display:none!important}
  #printfb{display:block!important;padding:10mm}
  #printfb svg{width:100%;height:auto}
}
</style></head><body>
<div class="top">
  <h1>真空球 · 工作台</h1>
  <div class="sub">四轴、四开关、七区与 34 行台账；十六格＝命题 18.2 的实物</div>
  <div class="sp"></div>
  <div class="seg" role="tablist">
    <button data-t="fig" class="on">图</button>
    <button data-t="sand">沙盘</button>
    <button data-t="ledger">台账</button>
    <button data-t="ask">九问</button>
  </div>
  <button class="btn g" id="auto">自动旋转</button>
  <button class="btn" id="reset">复位</button>
</div>
<div class="main">
  <aside class="rail" id="rail"></aside>
  <main class="stage" id="stage">
    <section class="panel on" id="fig">
      <h2>十六格超立方（命题 18.2）</h2>
      <p class="small">拖拽＝转 xy／xz；Shift＋拖拽＝转 xw／yw；滚轮＝缩放；双指＝缩放并平移。四个轴同时参与旋转，最后才投影。</p>
      <div class="mapwrap"><svg id="cube" viewBox="0 0 640 460" role="img" aria-label="十六格超立方，可拖拽旋转" tabindex="0"></svg></div>
      <div class="ctl">
        <label><input type="checkbox" id="ckA"> A：S4 劈成 S4a／S4b</label>
        <label><input type="checkbox" id="ckN"> N：S3 劈成 S3／S3*</label>
        <label><input type="checkbox" id="ckM"> M：掉出为并列线</label>
        <label><input type="checkbox" id="ckC"> 案例叠加</label>
        <label><input type="checkbox" id="ckT"> 参数轨迹</label>
      </div>
      <div id="counts" class="counts"></div>
      <p class="small" id="hint">悬停一个顶点看细节；点击把它钉到右栏。</p>
    </section>
    <section class="panel" id="sand">
      <h2>沙盘：拨四个轴，看落到哪一格</h2>
      <div class="sliders" id="axes"></div>
      <div class="ctl">
        <label><input type="checkbox" id="sA"> A＝1</label>
        <label><input type="checkbox" id="sN"> N＝1</label>
        <label><input type="checkbox" id="sM"> M＝1</label>
        <label><input type="checkbox" id="sG"> G＝1（只记画法）</label>
        <button class="btn s" id="clear">清空轨迹</button>
      </div>
      <div id="zoneout"></div>
      <ol id="why"></ol>
      <p class="small">轨迹点记的是（κ、ρ、σ̃、θ）的归一化位置，最多 120 点；它显示“怎么走到这一格”，不代替台账读数。</p>
    </section>
    <section class="panel" id="ledger">
      <h2>台账 · 34 行</h2>
      <div class="tabs" id="zf"></div>
      <div id="list"></div>
    </section>
    <section class="panel" id="ask">
      <h2>九问：拿到一个新领域</h2>
      <div id="qform"></div>
      <div id="qout" class="box">填完九问，给出暂定区与待补项。</div>
    </section>
  </main>
  <div class="grab" id="grab"></div>
  <aside class="drawer">
    <div class="dtabs" role="tablist">
      <button data-d="detail" class="on">细节</button>
      <button data-d="legend">图例</button>
      <button data-d="self">自检</button>
    </div>
    <div class="dbody" id="dbody"></div>
  </aside>
</div>
<div class="hover" id="hover"></div>
<div id="printfb"></div>
<script>
// <pure>
function zone(k,r,s,t,a,n){
  if(r===0&&k===1)return "S1";
  if(r===0&&s===1&&t===1)return "B1";
  if(r===0&&s===1&&t===0)return "S2";
  if(r===1&&t===1)return a?"S4b":"S4a";
  if(r===1&&t===0)return n?"S3":"S3*";
  if(r===0&&s===0&&t===1)return "B2";
  return "S0";
}
function cells(){
  const out=[];
  for(let k=0;k<2;k++)for(let r=0;r<2;r++)for(let s=0;s<2;s++)for(let t=0;t<2;t++){
    const set=new Set();
    for(const a of [0,1])for(const n of [0,1]) set.add(zone(k,r,s,t,a,n));
    out.push({k:k,r:r,s:s,t:t,z:[...set]});
  }
  return out;
}
function counts(){
  const c={};
  cells().forEach(cell=>{cell.z.forEach(z=>{c[z]=(c[z]||0)+1/cell.z.length;});});
  Object.keys(c).forEach(z=>{c[z]=Math.round(c[z]*100)/100;});
  return c;
}
// </pure>
const DATA=__CASES__, CH=__CH__, PPL=__PPL__, ZONES=__ZONES__;
const EXPECT={"S1":4,"S2":1,"S3":2,"S3*":2,"S4a":2,"S4b":2,"S0":1,"B1":1,"B2":1};
const SHADE={"S0":"#ffffff","S1":"#3a3a3a","S2":"#8a8a8a","S3":"#1f1f1f","S4a":"#a8a8a8","S4b":"#5f5f5f","B1":"#c9c9c9","B2":"#ededed","S3*":"#dcdcdc"};
const ZDESC={"S0":"真空：怎么切都一样；零点，不占案例","S1":"稀缺：容量击穿；角点与排队","S2":"选择：阈值判决；可重选","S3":"反身：次序依赖；无迟滞","S4a":"反馈迟滞：码可换；2C 带","S4b":"锁定迟滞：码不可换；棘轮","S5":"不可通约：只能并列","S6":"开维：换图，不是移位","B1":"窟窿：有实例、不设机制","B2":"窟窿：可证为空","S3*":"签名存疑：N＝0 的反身"};

// —— 四维：六个旋转平面，四轴同时参与，再投影 ——
let ang={xy:0.42,xz:0.18,xw:0.16,yz:0.10,yw:0.06,zw:0.09};
let zoom=1, panx=0, pany=0, spin=false;
const CX=320, CY=232, R=156;
function rot(v){
  let [x,y,z,w]=v;
  let c=Math.cos(ang.xy),s=Math.sin(ang.xy); [x,y]=[x*c-y*s,x*s+y*c];
  c=Math.cos(ang.xz);s=Math.sin(ang.xz); [x,z]=[x*c-z*s,x*s+z*c];
  c=Math.cos(ang.xw);s=Math.sin(ang.xw); [x,w]=[x*c-w*s,x*s+w*c];
  c=Math.cos(ang.yz);s=Math.sin(ang.yz); [y,z]=[y*c-z*s,y*s+z*c];
  c=Math.cos(ang.yw);s=Math.sin(ang.yw); [y,w]=[y*c-w*s,y*s+w*c];
  c=Math.cos(ang.zw);s=Math.sin(ang.zw); [z,w]=[z*c-w*s,z*s+w*c];
  return [x,y,z,w];
}
function project(v){
  const r=rot(v), w=r[3];
  const f=1/(2.05-w*0.55);            // w 直接参与透视
  const X=r[0]*f, Y=r[1]*f, Z=r[2]*f;
  const g=1/(2.35-Z*0.42);            // z 再参与一次
  return {x:CX+X*R*2.05*g*zoom+panx, y:CY+Y*R*2.05*g*zoom+pany, d:w};
}
const V=[]; for(let i=0;i<16;i++)V.push([(i&1)?1:-1,(i&2)?1:-1,(i&4)?1:-1,(i&8)?1:-1]);
const E=[]; for(let i=0;i<16;i++)for(let b=0;b<4;b++){const j=i^(1<<b);if(j>i)E.push([i,j]);}
function bits(v){return [v[0]>0?1:0,v[1]>0?1:0,v[2]>0?1:0,v[3]>0?1:0];}
function vz(v){const b=bits(v);return zone(b[0],b[1],b[2],b[3],1,1);}

// —— 折叠动画 ——
let fold={A:0,N:0,M:0}, foldT={A:0,N:0,M:0}, anim=null;
function ease(t){return t<.5?2*t*t:1-Math.pow(-2*t+2,2)/2;}
function target(){return {A:document.getElementById('ckA').checked?1:0,
  N:document.getElementById('ckN').checked?1:0,M:document.getElementById('ckM').checked?1:0};}
function startFold(){ if(anim)cancelAnimationFrame(anim); const t0=performance.now(), from={...fold}, to=target();
  function step(now){const p=Math.min(1,(now-t0)/420), e=ease(p);
    for(const k of ['A','N','M'])fold[k]=from[k]+(to[k]-from[k])*e;
    draw(); if(p<1)anim=requestAnimationFrame(step); else anim=null;}
  anim=requestAnimationFrame(step);
}
function offsetOf(z,p){
  let dx=0,dy=0;
  if(fold.A>0&&(z==='S4a'||z==='S4b')){dx+=(z==='S4b'?1:-1)*fold.A*34;dy+=(z==='S4b'?1:-1)*fold.A*10;}
  if(fold.N>0&&(z==='S3'||z==='S3*')){dx+=(z==='S3'?1:-1)*fold.N*30;dy+=(z==='S3'?1:-1)*fold.N*8;}
  if(fold.M>0){const ty=CY+150*zoom+pany;dy+=(ty-p.y)*fold.M;dx+=(CX+panx-p.x)*fold.M;}
  return [dx,dy];
}
function zoneOfVertex(v,flags){
  const b=bits(v);
  if(flags.M)return "S5";
  return zone(b[0],b[1],b[2],b[3],flags.A?1:0,flags.N?1:0);
}

// —— 画 ——
const svg=document.getElementById('cube'), hover=document.getElementById('hover');
const COLORS=['#1a1a1a','#b8862f','#9c2b1f','#2e86ab'];
let pinned=null, trace=[];
function draw(){
  const flags=target();
  const base=V.map(project);
  const pts=base.map((p,i)=>{const z=vz(V[i]);const [dx,dy]=offsetOf(z,p);return {x:p.x+dx,y:p.y+dy,d:p.d,z:z};});
  let s='';
  s+='<rect x="0" y="0" width="640" height="460" fill="none"/>';
  // 边：按深度分两层，浅色先画
  E.forEach(([i,j])=>{const a=pts[i],b=pts[j];const deep=(a.d+b.d)/2<0;
    s+=`<line x1="${a.x.toFixed(1)}" y1="${a.y.toFixed(1)}" x2="${b.x.toFixed(1)}" y2="${b.y.toFixed(1)}" stroke="${deep?'#c9c5b9':'#e3dfd3'}" stroke-width="${deep?1.1:.8}"/>`;});
  // 案例叠加：按区的顶点质心
  if(document.getElementById('ckC').checked){
    const cen={};
    pts.forEach(p=>{(cen[p.z]=cen[p.z]||[]).push(p);});
    Object.keys(cen).forEach((z,zi)=>{
      const ps=cen[z];const x=ps.reduce((a,p)=>a+p.x,0)/ps.length, y=ps.reduce((a,p)=>a+p.y,0)/ps.length;
      const cs=DATA.filter(d=>d.z===z);
      if(!cs.length)return;
      cs.forEach((c,ci)=>{
        const ang2=(ci/cs.length)*Math.PI*2, rr=8+4*Math.floor(ci/8);
        const px=x+Math.cos(ang2)*rr, py=y+Math.sin(ang2)*rr;
        s+=`<circle class="case" data-c="${DATA.indexOf(c)}" cx="${px.toFixed(1)}" cy="${py.toFixed(1)}" r="3.2" fill="${COLORS[2]}" opacity=".85"/>`;
      });
    });
  }
  // 轨迹
  if(trace.length>1){
    const tp=trace.map(q=>project([q[0]*2-1,q[1]*2-1,q[2]*2-1,q[3]*2-1]));
    s+=`<polyline points="${tp.map(p=>p.x.toFixed(1)+','+p.y.toFixed(1)).join(' ')}" fill="none" stroke="${COLORS[3]}" stroke-width="1.6" opacity=".75"/>`;
    const last=tp[tp.length-1];
    s+=`<circle cx="${last.x.toFixed(1)}" cy="${last.y.toFixed(1)}" r="4.5" fill="${COLORS[3]}"/>`;
  }
  // 顶点
  pts.forEach((p,i)=>{
    const z=zoneOfVertex(V[i],flags);
    const col=flags.M?'#dedede':(SHADE[z]||'#888');
    const stroke=(z==='S4b'||z==='S2')?COLORS[2]:'#333';
    s+=`<circle class="vx" data-i="${i}" tabindex="0" role="button" aria-label="${z}" cx="${p.x.toFixed(1)}" cy="${p.y.toFixed(1)}" r="${pinned===i?7.5:6}" fill="${col}" stroke="${stroke}" stroke-width="${pinned===i?2.4:1.3}"/>`;
    if(pinned===i)s+=`<circle cx="${p.x.toFixed(1)}" cy="${p.y.toFixed(1)}" r="12" fill="none" stroke="${COLORS[1]}" stroke-width="1.2"/>`;
  });
  s+=`<text x="14" y="22" font-size="12" fill="#555" font-family="serif">四维旋转：xy／xz／xw／yz／yw／zw 六个平面；投影含 w 与 z 两层透视</text>`;
  if(flags.M)s+=`<line x1="40" y1="430" x2="600" y2="430" stroke="${COLORS[2]}" stroke-width="2" stroke-dasharray="7 4"/><text x="40" y="420" font-size="11" fill="${COLORS[2]}">M＝1：掉出为一条并列线，排序失效</text>`;
  svg.innerHTML=s;
  svg.querySelectorAll('.vx').forEach(c=>{
    c.addEventListener('pointerenter',e=>showHover(+c.dataset.i,e));
    c.addEventListener('pointermove',e=>moveHover(e));
    c.addEventListener('pointerleave',hideHover);
    c.addEventListener('click',()=>{pinned=+c.dataset.i;detailVertex(pinned);draw();});
    c.addEventListener('keydown',e=>{if(e.key==='Enter'||e.key===' '){e.preventDefault();pinned=+c.dataset.i;detailVertex(pinned);draw();}});
  });
  svg.querySelectorAll('.case').forEach(c=>{
    c.addEventListener('pointerenter',e=>showCase(+c.dataset.c,e));
    c.addEventListener('pointermove',e=>moveHover(e));
    c.addEventListener('pointerleave',hideHover);
    c.addEventListener('click',()=>detailCase(+c.dataset.c));
  });
  const c=counts();
  const ok=Object.keys(EXPECT).every(z=>Math.abs((c[z]||0)-EXPECT[z])<1e-9);
  const el=document.getElementById('counts');
  el.className='counts'+(ok?'':' bad');
  el.textContent=`本页复现 16 格计数：S1 ${c.S1}｜S2 ${c.S2}｜S3 ${(c.S3||0)+(c['S3*']||0)}（其中 S3* ${c['S3*']||0}）｜S4a ${c.S4a}｜S4b ${c.S4b}｜S0 ${c.S0}｜B1 ${c.B1}｜B2 ${c.B2}　${ok?'✓ 与 classify.py 一致':'✗ 与 classify.py 不一致'}`;
}
function showHover(i,e){
  if(fold.M>0.5)return;
  const v=V[i],b=bits(v),z=zoneOfVertex(v,target());
  const ex=DATA.find(d=>d.z===zoneOfVertex(v,{A:1,N:1,M:0}))||{};
  hover.innerHTML=`<b>${z}</b>　${ZDESC[z]||''}<br>κ${b[0]?'>1':'≤1'}、ρ${b[1]?'>1':'≤1'}、σ̃${b[2]?'>1':'≤1'}、θ${b[3]?'>θ*':'≤θ*'}<br><span class="k">例：${ex.n||'—'}（章 ${ex.ch||'—'}；等级 ${ex.g||'—'}）</span>`;
  hover.style.display='block'; moveHover(e);
}
function showCase(i,e){const d=DATA[i];hover.innerHTML=`<b>${d.n}</b>　区 ${d.z}<br>章 ${d.ch}　等级 ${d.g}<br><span class="k">${d.fail||''}</span>`;hover.style.display='block';moveHover(e);}
function moveHover(e){hover.style.left=Math.min(innerWidth-260,e.clientX+14)+'px';hover.style.top=Math.min(innerHeight-120,e.clientY+14)+'px';}
function hideHover(){hover.style.display='none';}

// —— 交互：旋转、缩放、平移、手势 ——
let drag=null, pointers=new Map(), pinch=null;
svg.addEventListener('pointerdown',e=>{
  pointers.set(e.pointerId,{x:e.clientX,y:e.clientY});
  svg.setPointerCapture(e.pointerId);
  if(pointers.size===2){const [a,b]=[...pointers.values()];pinch={d:Math.hypot(a.x-b.x,a.y-b.y),z:zoom,px:panx,py:pany};drag=null;return;}
  drag={x:e.clientX,y:e.clientY,shift:e.shiftKey};svg.classList.add('drag');
});
svg.addEventListener('pointermove',e=>{
  if(pointers.has(e.pointerId))pointers.set(e.pointerId,{x:e.clientX,y:e.clientY});
  if(pinch&&pointers.size===2){const [a,b]=[...pointers.values()];const d=Math.hypot(a.x-b.x,a.y-b.y);zoom=Math.max(.5,Math.min(2.4,pinch.z*d/pinch.d));draw();return;}
  if(!drag)return;
  const dx=e.clientX-drag.x, dy=e.clientY-drag.y;
  if(drag.shift){ang.xw+=dx*0.006;ang.yw+=dy*0.006;}
  else {ang.xy+=dx*0.007;ang.xz+=dy*0.007;}
  drag={x:e.clientX,y:e.clientY,shift:drag.shift};draw();
});
function endPointer(e){pointers.delete(e.pointerId);if(pointers.size<2)pinch=null;if(!pointers.size){drag=null;svg.classList.remove('drag');}}
svg.addEventListener('pointerup',endPointer);svg.addEventListener('pointercancel',endPointer);
svg.addEventListener('wheel',e=>{e.preventDefault();zoom=Math.max(.5,Math.min(2.4,zoom*(e.deltaY>0?.92:1.08)));draw();},{passive:false});
svg.addEventListener('keydown',e=>{
  const k=e.key;let hit=true;
  if(k==='ArrowLeft')ang.xy-=.07;else if(k==='ArrowRight')ang.xy+=.07;
  else if(k==='ArrowUp')ang.xz-=.07;else if(k==='ArrowDown')ang.xz+=.07;
  else if(k==='+'||k==='=')zoom=Math.min(2.4,zoom*1.08);else if(k==='-')zoom=Math.max(.5,zoom*.92);
  else hit=false;
  if(hit){e.preventDefault();draw();}
});
document.getElementById('reset').onclick=()=>{ang={xy:.42,xz:.18,xw:.16,yz:.10,yw:.06,zw:.09};zoom=1;panx=0;pany=0;pinned=null;draw();};
document.getElementById('auto').onclick=function(){
  spin=!spin;this.classList.toggle('g',!spin);this.textContent=spin?'停止旋转':'自动旋转';
  if(spin){const loop=()=>{if(!spin)return;ang.xy+=.006;ang.zw+=.004;ang.xw+=.003;draw();requestAnimationFrame(loop);};requestAnimationFrame(loop);}
};
['ckA','ckN','ckM','ckC'].forEach(id=>document.getElementById(id).addEventListener('change',()=>{startFold();}));

// —— 沙盘 ——
const AX=[["κ","容量紧度","1.2"],["ρ","反身增益","0.8"],["σ̃","选择强度","0.8"],["θ","快慢比","0.7"]];
document.getElementById('axes').innerHTML=AX.map(([s,n,v],i)=>`<label for="ax${i}">${s}　${n}</label><input id="ax${i}" type="range" min="0" max="2" step="0.02" value="${v}"><output id="o${i}">—</output>`).join('');
let traceTimer=null;
function sand(push){
  const val=i=>+document.getElementById('ax'+i).value;
  [0,1,2,3].forEach(i=>document.getElementById('o'+i).textContent=val(i).toFixed(2));
  const [k,r,s,t]=[val(0),val(1),val(2),val(3)];
  const A=document.getElementById('sA').checked?1:0,N=document.getElementById('sN').checked?1:0,M=document.getElementById('sM').checked?1:0;
  const z=M?"S5":zone(k>1?1:0,r>1?1:0,s>1?1:0,t>1?1:0,A,N);
  document.getElementById('zoneout').innerHTML=`落点：<b>${z}</b>　${ZDESC[z]||''}　（κ${k>1?'>1':'≤1'}、ρ${r>1?'>1':'≤1'}、σ̃${s>1?'>1':'≤1'}、θ${t>1?'>θ*':'≤θ*'}；M=${M}、A=${A}、N=${N}）`;
  const steps=[];
  if(M)steps.push("步 1：M=1 → S5（总闸，后面不必问）");
  else if(r<=1&&k>1)steps.push("步 3：ρ≤1 且 κ>1 → S1（容量击穿，无论快慢）");
  else if(r<=1&&s>1)steps.push(t>1?"步 4：ρ≤1、σ̃>1、θ>θ* → B1（不可逆选择、无反馈）":"步 5：ρ≤1、σ̃>1、θ≤θ* → S2（阈值判决）");
  else if(r>1&&t>1)steps.push(A?"步 6：ρ>1、θ>θ*、A=1 → S4b（锁定迟滞）":"步 7：ρ>1、θ>θ*、A=0 → S4a（反馈迟滞）");
  else if(r>1&&t<=1)steps.push(N?"步 8：ρ>1、θ≤θ*、N=1 → S3（操作非对易）":"步 9：ρ>1、θ≤θ*、N=0 → S3*（签名存疑）");
  else if(r<=1&&s<=1&&t>1)steps.push("步 10：ρ≤1、σ̃≤1、θ>θ* → B2（可证为空）");
  else steps.push("步 11：其余 → S0（真空）");
  if(document.getElementById('sG').checked)steps.push("G=1：不落区，换图（层数或继承变了）");
  document.getElementById('why').innerHTML=steps.map(x=>`<li>${x}</li>`).join('');
  if(push){
    trace.push([Math.min(1,Math.max(0,k/2)),Math.min(1,Math.max(0,r/2)),Math.min(1,Math.max(0,s/2)),Math.min(1,Math.max(0,t/2))]);
    if(trace.length>120)trace.shift();
  }
  draw();
}
[0,1,2,3].forEach(i=>document.getElementById('ax'+i).addEventListener('input',()=>{if(traceTimer)clearTimeout(traceTimer);traceTimer=setTimeout(()=>{sand(true);},90);sand(false);}));
['sA','sN','sM','sG'].forEach(id=>document.getElementById(id).addEventListener('change',()=>{sand(true);}));
document.getElementById('clear').onclick=()=>{trace=[];draw();};

// —— 台账 ——
let zfilter='全部';
const ZF=['全部','S0','S1','S2','S3','S3*','S4a','S4b','S5','S6','B1','B2','L=1','N/A'];
document.getElementById('zf').innerHTML=ZF.map(z=>`<button data-z="${z}" class="${z==='全部'?'on':''}">${z}</button>`).join('');
function renderList(){
  const rows=DATA.filter(d=>zfilter==='全部'||d.z===zfilter);
  document.getElementById('list').innerHTML=rows.map(d=>`<div class="row" data-i="${DATA.indexOf(d)}" tabindex="0"><b>${d.n}</b><span class="z">${d.z}</span><span class="k">章 ${d.ch}｜${d.g}</span></div>`).join('')||'<p class="small">此区没有台账行；空区不是错。</p>';
  document.querySelectorAll('#list .row').forEach(r=>{
    r.addEventListener('click',()=>detailCase(+r.dataset.i));
    r.addEventListener('keydown',e=>{if(e.key==='Enter')detailCase(+r.dataset.i);});
  });
}
document.querySelectorAll('#zf button').forEach(b=>b.onclick=()=>{zfilter=b.dataset.z;document.querySelectorAll('#zf button').forEach(x=>x.classList.toggle('on',x===b));renderList();});

// —— 九问 ——
const Q=[["q1","有边界事件吗（击穿／翻转／锁定／不可逆）？"],["q2","观测层写清了吗（规范／存量／场／平台／包）？"],["q3","σ* 与 θ* 声明了吗？"],["q4","谁被切、切法贵不贵（κ）？"],["q5","有反馈吗（ρ）？"],["q6","选择压多大（σ̃）？"],["q7","慢变量多慢（θ）？"],["q8","码能不能换（A）？操作共享状态吗（N）？"],["q9","有没有共同量度（M）？有没有新层（G）？"]];
document.getElementById('qform').innerHTML=Q.map(([id,t])=>`<p style="font-size:13px;margin:6px 0">${t}<br><select id="${id}"><option value="">—</option><option value="1">是</option><option value="0">否</option><option value="na">N/A</option></select></p>`).join('')+`<button class="btn" id="qgo">给出暂定区</button>`;
document.getElementById('qgo').onclick=()=>{
  const g=id=>document.getElementById(id).value, miss=[];
  if(g('q1')!=='1')miss.push("准入：无边界事件 → N/A（不进图）");
  if(g('q3')!=='1')miss.push("阈值未声明 → 不可判");
  if(g('q2')!=='1')miss.push("观测层未写 → 区不可执行");
  let out="暂定：不可判（先补上面几项）";
  if(g('q1')==='1'&&g('q3')==='1'&&g('q2')==='1'){
    out=g('q9')==='1'?"暂定：S5（并列）":"暂定：需按四轴符号判（用“沙盘”拨一下；本页不替你填读数）";
  }
  document.getElementById('qout').innerHTML=`<p>${out}</p>`+(miss.length?`<p>待补：</p><ul>${miss.map(x=>`<li>${x}</li>`).join('')}</ul>`:'');
};

// —— 右栏 ——
function setDrawer(html){document.getElementById('dbody').innerHTML=html;}
function detailVertex(i){
  const b=bits(V[i]),z=zoneOfVertex(V[i],target());
  const ex=DATA.filter(d=>d.z===z).slice(0,3);
  setDrawer(`<h4>顶点 ${i}：${z}</h4><p class="k">κ${b[0]?'>1':'≤1'}、ρ${b[1]?'>1':'≤1'}、σ̃${b[2]?'>1':'≤1'}、θ${b[3]?'>θ*':'≤θ*'}</p><p>${ZDESC[z]||''}</p>`+
    (ex.length?ex.map(d=>`<div class="card"><b>${d.n}</b>　<span class="z">${d.z}</span><p class="k">章 ${d.ch}｜等级 ${d.g}</p><p>${d.fail||''}</p></div>`).join(''):'<p class="small">这一格暂无台账行；空区不是错。</p>')+
    `<p class="small">判定：先问 M、G，再看 ρ 与 κ；ρ&gt;1 时由 θ 与 A／N 分岔。此页与 analysis/classify.py 同源。</p>`);
}
function detailCase(i){const d=DATA[i];setDrawer(`<h4>${d.n}</h4><p>区：<span class="z">${d.z}</span>　等级：${d.g}</p><p class="k">主要章节：${d.ch}</p><p>签名：${d.sig||'—'}</p><p>失败线：${d.fail||'—'}</p><p class="small">来源：${d.src||'—'}</p>`);document.querySelectorAll('.dtabs button').forEach(b=>b.classList.toggle('on',b.dataset.d==='detail'));}
function detailChapter(n){
  const c=CH.find(x=>x.n===n), p=PPL.find(x=>x[0]===String(n));
  const rel=DATA.filter(d=>d.ch.split('、').map(Number).includes(n));
  setDrawer(`<h4>第 ${n} 章　${c?c.t:''}</h4><p class="k">${c?c.part:''}</p>`+
    (p?`<div class="card"><b>人物账：${p[1]}（${p[2]}）</b><p class="k">${p[3]}</p><p>${p[4]}　落点 ${p[5]}｜等级 ${p[6]}</p></div>`:'<p class="small">本章无人物账。</p>')+
    `<p class="k">本章主要台账行：</p>`+(rel.length?rel.map(d=>`<div class="card"><b>${d.n}</b>　<span class="z">${d.z}</span></div>`).join(''):'<p class="small">无；本章是画法或边界章。</p>'));
}
document.querySelectorAll('.dtabs button').forEach(b=>b.onclick=()=>{
  document.querySelectorAll('.dtabs button').forEach(x=>x.classList.toggle('on',x===b));
  if(b.dataset.d==='legend')setDrawer(legendHTML());
  else if(b.dataset.d==='self')setDrawer(selfHTML());
  else setDrawer('<p class="small">悬停或点击一个顶点／一条台账行，细节显示在这里。</p>');
});
function legendHTML(){
  return '<h4>图例</h4>'+Object.keys(ZDESC).map(z=>`<div class="legend"><span class="sw" style="background:${SHADE[z]||'#ddd'}"></span><b>${z}</b>　${ZDESC[z]}</div>`).join('')+
  '<p class="small">灰度承担不了区分，所以颜色只作强调：朱色＝失败线／已触发，青色＝数据／轨迹，赭色＝钉住与选中。打印回退为图 9.3 的静帧。</p>';
}
function selfHTML(){
  const c=counts(), ok=Object.keys(EXPECT).every(z=>Math.abs((c[z]||0)-EXPECT[z])<1e-9);
  return `<h4>自检</h4><p class="${ok?'':'bad'}">十六格枚举：${ok?'与 analysis/classify.py 逐格一致 ✓':'与 classify.py 不一致 ✗'}</p>`+
  '<table><tr><th>格</th><th>本页</th><th>classify.py</th></tr>'+Object.keys(EXPECT).map(z=>`<tr><td>${z}</td><td>${(c[z]||0).toFixed(2)}</td><td>${EXPECT[z]}</td></tr>`).join('')+'</table>'+
  '<p class="small">JS 树是 classify.py 中 zone() 的逐行移植；十六格枚举与归一计数同源。改树要同时改两处，并跑 classify.py 与 tree_check.py。</p>';
}

// —— 左栏 ——
function buildRail(){
  let html='', last='';
  CH.forEach(c=>{
    if(c.part!==last){html+=`<div class="part">${c.part}</div>`;last=c.part;}
    html+=`<a data-ch="${c.n}" tabindex="0">${c.n}　${c.t}</a>`;
  });
  html+='<div class="ppl"><div class="part">人物账 · 35</div>';
  PPL.forEach(p=>{html+=`<a data-ch="${p[0]}" tabindex="0">${p[2]}　${p[1]}</a>`;});
  html+='</div>';
  const rail=document.getElementById('rail'); rail.innerHTML=html;
  rail.querySelectorAll('a').forEach(a=>{
    const go=()=>{rail.querySelectorAll('a').forEach(x=>x.classList.toggle('on',x===a));detailChapter(+a.dataset.ch);};
    a.addEventListener('click',go);
    a.addEventListener('keydown',e=>{if(e.key==='Enter'){e.preventDefault();go();}});
  });
}

// —— 打印回退：图 9.3 的静帧 ——
function drawPrintFallback(){
  const box=document.getElementById('printfb');
  const p=V.map(v=>project(v));
  let s=`<svg viewBox="0 0 620 360"><rect width="620" height="360" fill="#fff"/><g font-family="serif" font-size="12" fill="#1a1a1a"><text x="20" y="24">图 9.3　十六格超立方（工作台打印回退静帧）</text></g>`;
  E.forEach(([i,j])=>{s+=`<line x1="${p[i].x.toFixed(1)}" y1="${(p[i].y-40).toFixed(1)}" x2="${p[j].x.toFixed(1)}" y2="${(p[j].y-40).toFixed(1)}" stroke="#b9b5a8" stroke-width="0.9"/>`;});
  p.forEach((q,i)=>{const z=vz(V[i]);s+=`<circle cx="${q.x.toFixed(1)}" cy="${(q.y-40).toFixed(1)}" r="4.5" fill="${SHADE[z]||'#888'}" stroke="#333" stroke-width="1.1"/><text x="${(q.x+8).toFixed(1)}" y="${(q.y-44).toFixed(1)}" font-size="9" fill="#333">${z}</text>`;});
  s+=`<text x="20" y="340" font-size="10" fill="#555">静帧视角固定；交互见 HTML 版。数据：命题 18.2 的 16 格。</text></svg>`;
  box.innerHTML=s;
}

// —— 切换 ——
document.querySelectorAll('.seg button').forEach(b=>b.onclick=()=>{
  document.querySelectorAll('.seg button').forEach(x=>x.classList.toggle('on',x===b));
  document.querySelectorAll('.panel').forEach(p=>p.classList.toggle('on',p.id===b.dataset.t));
  if(b.dataset.t==='fig')draw();
  if(b.dataset.t==='sand')sand(false);
});
buildRail();renderList();sand(false);draw();drawPrintFallback();
setDrawer('<p class="small">悬停或点击一个顶点／一条台账行，细节显示在这里；点“图例”看七区灰度，点“自检”看十六格逐格比对。</p>');
</script></body></html>
"""


def main():
    cases = load_cases()
    chs = load_chapters()
    zones = {s[0]: {"name": s[1], "desc": s[2]} for s in [
        ("S0", "真空", "怎么切都一样；零点，不占案例"), ("S1", "稀缺", "容量击穿；角点与排队"),
        ("S2", "选择", "阈值判决；可重选"), ("S3", "反身", "次序依赖；无迟滞"),
        ("S4a", "反馈迟滞", "码可换；2C 带"), ("S4b", "锁定迟滞", "码不可换；棘轮"),
        ("S5", "不可通约", "只能并列"), ("S6", "开维", "换图，不是移位"),
        ("B1", "窟窿", "有实例、不设机制"), ("B2", "窟窿", "可证为空"),
        ("S3*", "签名存疑", "N=0 的反身")]}
    html = (HTML.replace("__CASES__", json.dumps(cases, ensure_ascii=False, separators=(",", ":")))
                .replace("__CH__", json.dumps(chs, ensure_ascii=False, separators=(",", ":")))
                .replace("__PPL__", json.dumps(PPL, ensure_ascii=False, separators=(",", ":")))
                .replace("__ZONES__", json.dumps(zones, ensure_ascii=False, separators=(",", ":"))))
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    open(OUT, "w", encoding="utf-8").write(html)
    print(f"wrote {OUT} {os.path.getsize(OUT)/1024:.0f} KB, {len(cases)} cases, {len(chs)} chapters")


if __name__ == "__main__":
    main()
