# -*- coding: utf-8 -*-
"""给《裂图》的两个可视化文件注入「公式推演」面板（离线、零依赖）。

为什么单独一个脚本
  explorer / reader 由 make_atlas.py / make_reader.py 生成；直接改生成物，
  下一轮重建就被冲掉。所以把面板做成后处理：生成完再注入，按 marker 幂等。

注入三张卡（与正文同一口径）：
  1) L = Vol / Cap                      —— 负载与平均线 L=1
  2) k ≤ 2√c，K_island ≈ k/(2√c)        —— 首断线与孤岛数（带一条实时曲线）
  3) κ* = 2c/(d ln2)                    —— 两书咬合：内点（粗码）还是角点（裂图）

用法：
  "$PY" _series/tools/inject_formula_lab.py graph-fracture
"""
from __future__ import annotations

import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
DROP = r"C:\Users\16103\Downloads\李毅芃作品集\可视化阅读台"
MARK = 'id="flab"'

SNIPPET = r'''
<!-- flab: 公式推演（inject_formula_lab.py；幂等，勿手改） -->
<div id="flab-btn" title="公式推演">∑ 公式推演</div>
<div id="flab" hidden>
  <div class="flab-box" role="dialog" aria-modal="true" aria-label="裂图公式推演">
    <div class="flab-head">
      <div><b>裂图 · 公式推演</b><span>拖动滑块；三张卡与正文 (3.1)、(38.2)、(38.12) 同一口径。</span></div>
      <button id="flab-close" aria-label="关闭">×</button>
    </div>
    <div class="flab-grid">
      <section class="flab-card">
        <h4>1　负载：L = Vol / Cap</h4>
        <label>Vol（实际往来）<input id="f-vol" type="range" min="10" max="1000" value="400"><output id="o-vol">400</output></label>
        <label>Cap（能被计入）<input id="f-cap" type="range" min="10" max="1000" value="200"><output id="o-cap">200</output></label>
        <div class="flab-out"><b id="o-L">2.00</b><span id="b-L">L &gt; 1：越过平均线</span></div>
        <p>平均线 L = 1 只说明“平均而言已经超了”；首断看峰值线，见第 2 张卡。</p>
      </section>
      <section class="flab-card">
        <h4>2　首断：k ≤ 2√c</h4>
        <label>k（格数）<input id="f-k" type="range" min="1" max="120" value="40"><output id="o-k">40</output></label>
        <label>c（单缝容量）<input id="f-c" type="range" min="1" max="100" value="25"><output id="o-c">25</output></label>
        <div class="flab-out"><b id="o-th">10.0</b><span id="b-th">k / 2√c = 4.00</span></div>
        <svg id="f-plot" viewBox="0 0 260 90" preserveAspectRatio="none" aria-label="K_island 随 k 变化">
          <line x1="0" y1="45" x2="260" y2="45" stroke="#c9bda3" stroke-width="1" stroke-dasharray="4 4"/>
          <polyline id="f-line" fill="none" stroke="#b8862f" stroke-width="2" points=""/>
          <circle id="f-dot" r="3.5" fill="#1f3b57" cx="0" cy="45"/>
        </svg>
        <p>横轴 k，纵轴 K_island ≈ k/(2√c)；虚线 K=1。点过虚线，一块碎成多块。</p>
      </section>
      <section class="flab-card">
        <h4>3　咬合：κ* = 2c / (d ln2)</h4>
        <label>c（单缝容量）<input id="f-c2" type="range" min="1" max="100" value="25"><output id="o-c2">25</output></label>
        <label>d（失真常数）<input id="f-d" type="range" min="10" max="200" value="83"><output id="o-d">0.083</output></label>
        <label>κ = w/(T+λ)<input id="f-kap" type="range" min="1" max="1200" value="10"><output id="o-kap">10</output></label>
        <div class="flab-out"><b id="o-ks">866</b><span id="b-ks">κ &lt; κ*：内点（粗码）</span></div>
        <p>κ 越过 κ*，天花板才咬合：系统不经过渡，从内点直接落到角点，碎成 K_island 块。</p>
      </section>
    </div>
  </div>
</div>
<style>
#flab-btn{position:fixed;right:18px;bottom:18px;z-index:99998;background:#1f3b57;color:#fff;
  border:0;border-radius:999px;padding:9px 15px;font:13px/1 "Noto Sans SC","Microsoft YaHei",sans-serif;
  cursor:pointer;box-shadow:0 6px 18px rgba(31,59,87,.28)}
#flab-btn:hover{background:#2f5677}
#flab{position:fixed;inset:0;z-index:99999;background:rgba(20,22,26,.45);
  display:flex;align-items:center;justify-content:center;padding:16px}
#flab[hidden]{display:none}
.flab-box{background:#fbfaf7;color:#1c1c1c;border:1px solid #e2dccd;border-radius:14px;
  width:min(980px,100%);max-height:92vh;overflow:auto;padding:18px 20px 14px;
  font:14px/1.65 "Noto Sans SC","Microsoft YaHei",sans-serif;box-shadow:0 18px 50px rgba(0,0,0,.25)}
.flab-head{display:flex;justify-content:space-between;gap:12px;align-items:flex-start;margin-bottom:12px}
.flab-head b{font-size:17px;color:#1f3b57;display:block}
.flab-head span{font-size:12px;color:#6b6255}
#flab-close{border:1px solid #e2dccd;background:#fff;border-radius:8px;width:32px;height:32px;font-size:20px;cursor:pointer;color:#6b6255}
.flab-grid{display:grid;grid-template-columns:repeat(auto-fit,minmax(260px,1fr));gap:12px}
.flab-card{background:#fff;border:1px solid #e2dccd;border-radius:12px;padding:12px 14px}
.flab-card h4{margin:0 0 8px;font-size:14px;color:#1f3b57}
.flab-card label{display:grid;grid-template-columns:1fr 44px;gap:6px 8px;align-items:center;font-size:12px;color:#4a463d;margin:6px 0}
.flab-card input[type=range]{grid-column:1/2;width:100%;accent-color:#b8862f}
.flab-card output{grid-column:2/3;text-align:right;font-variant-numeric:tabular-nums;color:#1c1c1c}
.flab-out{margin:10px 0 4px;padding:8px 10px;background:#faf8f3;border-left:3px solid #b8862f;border-radius:0 8px 8px 0}
.flab-out b{font-size:22px;color:#1f3b57;display:block;font-family:"Times New Roman",serif}
.flab-out span{font-size:12px;color:#6b6255}
.flab-card p{margin:6px 0 0;font-size:11.5px;color:#8c8c8c;line-height:1.6}
#f-plot{width:100%;height:70px;margin-top:8px;background:#faf8f3;border-radius:6px}
</style>
<script>
(function(){
  var by=function(id){return document.getElementById(id)};
  function txt(id,v){var e=by(id);if(e)e.textContent=v}
  function num(id){return parseFloat(by(id).value)}
  function bind(id){var el=by('f-'+id); if(!el) return; el.addEventListener('input',function(){
    var v=el.value; txt('o-'+id, id==='d'?(v/1000).toFixed(3):v); draw()})}
  function draw(){
    var vol=num('f-vol'), cap=num('f-cap');
    var L=cap?vol/cap:0;
    txt('o-L',L.toFixed(2));
    txt('b-L',L>=1?'L ≥ 1：越过平均线':'L < 1：平均还没超');
    var k=num('f-k'), c=num('f-c'), th=2*Math.sqrt(c);
    txt('o-th',th.toFixed(1));
    var K=k/th;
    txt('b-th','k / 2√c = '+K.toFixed(2)+(K>1?'　→ 碎成 '+Math.ceil(K)+' 块':'　→ 仍是一块'));
    // 曲线：K = k/(2√c)，横轴 k
    var pts=[], maxK=6, W=260, H=90;
    for(var x=1;x<=120;x++){var y=x/th; if(y>maxK) break; pts.push((x/120*W).toFixed(1)+','+(H-(y/maxK*H)).toFixed(1))}
    by('f-line').setAttribute('points',pts.join(' '));
    var yk=Math.min(K,maxK);
    by('f-dot').setAttribute('cx',(k/120*W).toFixed(1));
    by('f-dot').setAttribute('cy',(H-(yk/maxK*H)).toFixed(1));
    var c2=num('f-c2'), d=num('f-d')/1000, kap=num('f-kap');
    var ks=2*c2/(d*Math.LN2);
    txt('o-ks',ks.toFixed(0));
    txt('b-ks',kap<ks?'κ < κ*：内点（粗码）':'κ ≥ κ*：角点（裂图）');
  }
  ['vol','cap','k','c','c2','d','kap'].forEach(bind);
  by('flab-btn').addEventListener('click',function(){by('flab').hidden=false;draw()});
  by('flab-close').addEventListener('click',function(){by('flab').hidden=true});
  by('flab').addEventListener('click',function(e){if(e.target===by('flab'))by('flab').hidden=true});
  document.addEventListener('keydown',function(e){if(e.key==='Escape')by('flab').hidden=true});
  txt('o-d','0.083');
  draw();
  if(location.hash==='#flab') by('flab').hidden=false;
})();
</script>
<!-- /flab -->
'''


def inject(path: str) -> bool:
    if not os.path.exists(path):
        return False
    s = open(path, encoding="utf-8").read()
    if MARK in s:
        return False
    if "</body>" not in s:
        return False
    s = s.replace("</body>", SNIPPET + "\n</body>", 1)
    open(path, "w", encoding="utf-8", newline="\n").write(s)
    return True


def targets(repo: str):
    slug = repo
    base = os.path.join(ROOT, repo)
    return [
        os.path.join(base, "assets", f"{slug}-explorer.html"),
        os.path.join(base, "assets", f"{slug}-reader.html"),
        os.path.join(base, "interactive", f"{slug}-explorer.html"),
        os.path.join(base, "interactive", f"{slug}-reader.html"),
        os.path.join(base, "release", f"{slug}-explorer.html"),
        os.path.join(base, "release", f"{slug}-reader.html"),
        os.path.join(DROP, f"{slug}-explorer.html"),
        os.path.join(DROP, f"{slug}-reader.html"),
    ]


def main(argv):
    repo = argv[0] if argv else "graph-fracture"
    n = 0
    for p in targets(repo):
        if inject(p):
            n += 1
            print("  +", p)
    print(f"flab: {n} 个文件已注入（已存在的跳过）")
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
