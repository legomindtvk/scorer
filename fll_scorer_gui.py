#!/usr/bin/env python3
"""Animated desktop window for the BIOGLOW Robot Game scorer.

Install once:  pip install pywebview
Run:           python fll_scorer_gui.py
Keep fll_scorer.py (the scoring rules) in the same folder.
"""
import fll_scorer as rules


class Api:
    """What the window can ask Python for."""

    def layout(self):
        return [
            {"id": sid, "name": name.replace(rules.NE, ""), "constraint": rules.NE in name,
             "questions": [{"key": k, "text": t, "choices": c if isinstance(c, int) else list(c)}
                           for k, t, c, _ in qs]}
            for sid, name, qs in rules.SECTIONS
        ]

    def state(self, answers):
        """Apply prerequisites, then score."""
        clean, enabled = {}, {}
        for _, _, questions in rules.SECTIONS:
            for key, _, choices, when in questions:
                top = choices if isinstance(choices, int) else len(choices) - 1
                default = {"tokens": 6, "habitat": 1, "dock": None}.get(key, 0)
                value = answers.get(key, default)
                enabled[key] = bool(when is None or when(clean))
                if not enabled[key]:
                    value = 0
                elif value is not None:
                    value = max(0, min(int(value), top))
                    if key == "station_mat":
                        value = min(value, clean["station"])
                clean[key] = value
        points = rules.score(clean)
        return {"answers": clean, "enabled": enabled, "points": points,
                "total": sum(points.values()), "max": self._maxima()}

    def _maxima(self):
        full = {}
        for _, _, questions in rules.SECTIONS:
            for key, _, c, _ in questions:
                full[key] = c if isinstance(c, int) else len(c) - 1
        return rules.score(full)


HTML = r"""<!doctype html>
<html lang="et"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>Bioglow punktitabel</title>
<link href="https://fonts.googleapis.com/css2?family=Chakra+Petch:wght@500;700&family=IBM+Plex+Sans:wght@400;600&display=swap" rel="stylesheet">
<style>
:root{
  --base:#071412;--panel:#0d211d;--panel-glow:#112e27;--line:#1d4239;
  --text:#e6fff6;--dim:#7fb3a3;
  --bio:#2ef29f;--cyan:#38d9ff;--amber:#ffb547;
  --head:"Chakra Petch",ui-monospace,Consolas,monospace;
  --body:"IBM Plex Sans",system-ui,sans-serif;
  --ease:cubic-bezier(.2,.9,.2,1)
}
*{box-sizing:border-box;margin:0}
html,body{height:100%}
body{
  font-family:var(--body);color:var(--text);overflow:hidden;
  background:radial-gradient(circle at 22% 50%,#0e2d24 0%,var(--base) 60%,#040c0b 100%)
}
canvas{position:fixed;inset:0;width:100%;height:100%;pointer-events:none}
main{position:relative;display:grid;grid-template-columns:minmax(350px,32%) 1fr;height:100%}
h1,h2,.total,.pts,.seg button,#reset,.eyebrow{font-family:var(--head)}
aside{
  display:flex;flex-direction:column;justify-content:center;align-items:center;
  gap:2.6vh;padding:24px;border-right:1px solid var(--line);
  background:linear-gradient(180deg,#071412dd,#05100ecc);
  backdrop-filter:blur(6px);min-height:0
}
.brand{align-self:flex-start}
h1{font-size:28px;letter-spacing:.03em;color:var(--text);text-shadow:0 0 18px #2ef29f33}
.eyebrow{font-size:11px;letter-spacing:.14em;color:var(--bio);text-transform:uppercase;margin-top:2px;opacity:.9}
.gauge{width:min(100%,64vh);aspect-ratio:1;filter:drop-shadow(0 0 24px #2ef29f1a)}
.track{fill:none;stroke:var(--line);stroke-width:14;stroke-linecap:round}
.fill{fill:none;stroke:var(--bio);stroke-width:14;stroke-linecap:round;transition:stroke-dasharray .7s var(--ease),stroke .3s,filter .3s}
.fill.full{stroke:var(--amber);filter:drop-shadow(0 0 6px #ffb54788)}
.hit{fill:none;stroke:transparent;stroke-width:34;cursor:pointer;pointer-events:stroke}
.hit:hover{stroke:#2ef29f2a}
.hit:focus-visible{outline:none;stroke:#ffb54777}
.tag{fill:var(--dim);font:700 10.5px var(--head);text-anchor:middle;dominant-baseline:middle}
.sweep{fill:none;stroke:var(--cyan);stroke-width:1.5;stroke-dasharray:60 400;animation:spin 5s linear infinite;opacity:.75}
.ticks{fill:none;stroke:#2ef29f3a;stroke-width:4;stroke-dasharray:1.5 8;animation:spin 60s linear infinite reverse}
@keyframes spin{to{transform:rotate(360deg)}}
.total{fill:var(--text);font-size:58px;font-weight:700;text-anchor:middle;font-variant-numeric:tabular-nums}
.of{fill:var(--bio);font:500 12px var(--head);text-anchor:middle;letter-spacing:.06em}
#reset{
  font-size:15px;font-weight:700;color:var(--text);background:var(--panel);
  border:1px solid var(--line);border-radius:10px 3px 10px 3px;
  padding:11px 26px;cursor:pointer;transition:.2s
}
#reset:hover{border-color:var(--bio);box-shadow:0 0 14px #2ef29f33}
#reset.arm{background:var(--amber);border-color:var(--amber);color:var(--base);box-shadow:0 0 18px #ffb54755}
#list{
  overflow-y:auto;padding:20px;display:grid;
  grid-template-columns:repeat(auto-fill,minmax(400px,1fr));gap:12px;
  align-content:start;scroll-behavior:smooth;scrollbar-width:thin;scrollbar-color:var(--line) transparent
}
section{
  position:relative;padding:14px 16px;
  background:#0d211dd9;backdrop-filter:blur(4px);
  border:1px solid var(--line);border-left:3px solid var(--line);
  border-radius:12px 3px 12px 3px;
  transition:border-color .3s,background .3s,box-shadow .3s
}
section.lit{
  border-left-color:var(--bio);
  background:linear-gradient(135deg,#112e27e6,#0d211dd9);
  box-shadow:0 0 18px #2ef29f12
}
section.ping{animation:ping 1.2s}
@keyframes ping{20%,60%{border-color:var(--amber);box-shadow:0 0 22px #ffb54766}}
header{display:flex;align-items:baseline;gap:10px}
h2{font-size:18px;flex:1}
h2 small{font-size:13px;color:var(--cyan);margin-right:10px}
.pts{font-weight:700;color:var(--amber)}
.pts.pop{animation:flick .35s steps(2,end)}
@keyframes flick{0%,60%{opacity:.15}}
.note{font-size:12px;color:var(--dim);margin-top:3px}
.q{display:flex;flex-wrap:wrap;align-items:center;justify-content:space-between;gap:8px;margin-top:10px;transition:opacity .3s}
.q.off{opacity:.32}
.q p{flex:1 1 180px;font-size:14px;line-height:1.4}
.seg{position:relative;display:flex;background:var(--base);border:1px solid var(--line);border-radius:6px 2px 6px 2px;overflow:hidden}
.seg button{
  position:relative;z-index:1;font-size:14px;font-weight:700;color:var(--text);
  background:none;border:0;min-width:38px;padding:7px 10px;cursor:pointer;
  text-transform:capitalize;transition:color .2s
}
.seg button[aria-pressed=true]{color:var(--base)}
.seg button:disabled{cursor:default}
.blob{
  position:absolute;top:0;bottom:0;left:0;
  background:linear-gradient(135deg,var(--bio),var(--cyan));
  opacity:0;transition:transform .3s var(--ease),width .3s var(--ease),opacity .2s
}
button:focus-visible{outline:2px solid var(--amber);outline-offset:2px}
@media (max-width:860px){body{overflow:auto}main{display:block;height:auto}#list{overflow:visible;grid-template-columns:1fr}.gauge{width:min(100%,380px)}}
@media (prefers-reduced-motion:reduce){*{animation:none!important;transition:none!important;scroll-behavior:auto!important}}
</style></head><body>
<canvas id="sky"></canvas>
<main>
 <aside>
  <div class="brand">
   <h1>Bioglow punktitabel</h1>
   <div class="eyebrow">Elurikkus // Telemeetria</div>
  </div>
  <svg class="gauge" viewBox="-190 -190 380 380" aria-label="Punktid sektsioonide kaupa">
   <circle class="ticks" r="102"/><circle class="sweep" r="88"/>
   <g id="arcs"></g>
   <text class="total" y="14" id="total">0</text><text class="of" y="38" id="of"></text>
  </svg>
  <button id="reset">Uus mäng</button>
 </aside>
 <div id="list"></div>
</main>
<script>
const $=s=>document.querySelector(s), NS="http://www.w3.org/2000/svg";
const calm=matchMedia("(prefers-reduced-motion: reduce)").matches;
let layout, state, shown=0, answers={}, busy=Promise.resolve();

function el(tag,props={},parent){const n=document.createElement(tag);Object.assign(n,props);parent&&parent.append(n);return n}
function svg(tag,attrs,parent){const n=document.createElementNS(NS,tag);for(const k in attrs)n.setAttribute(k,attrs[k]);parent.append(n);return n}

function build(){
  layout.forEach((s,i)=>{
    const step=360/layout.length, a0=(i-.5)*step+3.5, a1=(i+.5)*step-3.5;
    const at=(a,r)=>[r*Math.sin(a*Math.PI/180),-r*Math.cos(a*Math.PI/180)];
    const d=`M${at(a0,134)}A134 134 0 0 1 ${at(a1,134)}`;
    svg("path",{d,class:"track"},$("#arcs"));
    svg("path",{d,class:"fill",id:"a-"+s.id,pathLength:100,"stroke-dasharray":"0 100"},$("#arcs"));
    const hit=svg("path",{d,class:"hit",tabindex:0,role:"button","aria-label":s.name},$("#arcs"));
    const go=()=>{const c=$("#s-"+s.id);c.scrollIntoView({block:"center"});c.classList.remove("ping");void c.offsetWidth;c.classList.add("ping")};
    hit.onclick=go;hit.onkeydown=e=>{if(e.key==="Enter"||e.key===" "){e.preventDefault();go()}};
    const [x,y]=at(i*step,162);
    svg("text",{class:"tag",x,y},$("#arcs")).textContent=s.id.replace(/^M0?/,"");

    const card=el("section",{id:"s-"+s.id},$("#list")), head=el("header",{},card), h=el("h2",{},head);
    if(s.id.startsWith("M"))el("small",{textContent:s.id},h);
    h.append(s.name); el("span",{className:"pts",id:"v-"+s.id},head);
    if(s.constraint)el("div",{className:"note",textContent:"Annab punkte ainult siis, kui ükski varustus ei puuduta mudelit"},card);
    s.questions.forEach(q=>{
      const row=el("div",{className:"q",id:"q-"+q.key},card); el("p",{textContent:q.text},row);
      const seg=el("div",{className:"seg",role:"group"},row); seg.setAttribute("aria-label",q.text); el("i",{className:"blob"},seg);
      const names=typeof q.choices==="number"?[...Array(q.choices+1).keys()]:q.choices;
      names.forEach((name,v)=>{el("button",{textContent:name,type:"button",onclick:()=>set(q.key,v)},seg)});
    });
  });
}

function set(key,v){answers[key]=v;refresh()}
function refresh(){busy=busy.then(async()=>{const prev=state;state=await pywebview.api.state(answers);paint(prev)})}

function paint(prev){
  for(const s of layout){
    const n=state.points[s.id], max=state.max[s.id], f=n/max, v=$("#v-"+s.id), arc=$("#a-"+s.id);
    v.textContent=n+" / "+max;
    if(prev&&prev.points[s.id]!==n){v.classList.remove("pop");void v.offsetWidth;v.classList.add("pop")}
    $("#s-"+s.id).classList.toggle("lit",n>0);
    arc.setAttribute("stroke-dasharray",`${100*f} 100`);
    arc.classList.toggle("full",f===1);
    for(const q of s.questions){
      const row=$("#q-"+q.key), on=state.enabled[q.key], val=state.answers[q.key];
      row.classList.toggle("off",!on);
      const blob=row.querySelector(".blob");
      row.querySelectorAll("button").forEach((b,i)=>{
        b.disabled=!on; const sel=on&&val===i; b.setAttribute("aria-pressed",sel);
        if(sel){blob.style.width=b.offsetWidth+"px";blob.style.transform=`translateX(${b.offsetLeft}px)`}
      });
      blob.style.opacity=on&&val!==null?1:0;
    }
  }
  $("#of").textContent=Object.values(state.max).reduce((a,b)=>a+b,0)+" punktist";
  if(prev&&state.total>prev.total)pulse();
  count(state.total);
}

let raf;
function count(to){
  cancelAnimationFrame(raf); const from=shown, t0=performance.now();
  const step=t=>{const k=calm?1:Math.min(1,Math.max(0,(t-t0)/600));shown=Math.round(from+(to-from)*(1-(1-k)**3));$("#total").textContent=shown;if(k<1)raf=requestAnimationFrame(step)};
  step(t0);
}

const sky=$("#sky"), ctx=sky.getContext("2d"), G=48;
const runs=Array.from({length:12},(_,i)=>({
  across:i%2,lane:Math.random(),pos:Math.random(),
  speed:.00005+Math.random()*.00011,
  hue:i%3===0?"#38d9ff":"#2ef29f"
}));
const spores=Array.from({length:36},(_,i)=>({
  x:Math.random(),y:Math.random(),r:1.2+Math.random()*2.6,
  vx:(Math.random()-.5)*.000018,vy:-.000012-Math.random()*.000024,
  phase:Math.random()*Math.PI*2,
  color:i%4===0?"#38d9ff":i%5===0?"#ffb547":"#2ef29f"
}));
let flash=0, last=0;
function pulse(){flash=1}
function size(){sky.width=innerWidth;sky.height=innerHeight;if(state)paint(state)}
function draw(t){
  const w=sky.width,h=sky.height,dt=Math.min(50,t-last);last=t;ctx.clearRect(0,0,w,h);

  // Subtle tech grid
  ctx.globalAlpha=.18+.22*flash;ctx.strokeStyle="#1d4239";ctx.lineWidth=1;ctx.beginPath();
  for(let x=.5;x<w;x+=G){ctx.moveTo(x,0);ctx.lineTo(x,h)}
  for(let y=.5;y<h;y+=G){ctx.moveTo(0,y);ctx.lineTo(w,y)}
  ctx.stroke();

  // Circuit data traces
  for(const r of runs){
    if(!calm)r.pos=(r.pos+r.speed*dt*(1+4*flash))%1;
    const len=r.across?w:h, lane=Math.floor(r.lane*(r.across?h:w)/G)*G+.5, head=r.pos*(len+160);
    const [x0,y0,x1,y1]=r.across?[head-160,lane,head,lane]:[lane,head-160,lane,head];
    const g=ctx.createLinearGradient(x0,y0,x1,y1);
    g.addColorStop(0,r.hue+"00");g.addColorStop(1,r.hue);
    ctx.globalAlpha=.45+.2*flash;ctx.strokeStyle=g;ctx.lineWidth=2;
    ctx.beginPath();ctx.moveTo(x0,y0);ctx.lineTo(x1,y1);ctx.stroke();
  }

  // Drifting bioluminescent spores / fireflies
  for(const s of spores){
    if(!calm){
      s.x=(s.x+s.vx*dt+1)%1;
      s.y=(s.y+s.vy*dt*(1+3*flash)+1)%1;
      s.phase+=dt*.0018;
    }
    const px=s.x*w, py=s.y*h, glow=.35+.45*(.5+.5*Math.sin(s.phase))+flash*.3;
    const rad=ctx.createRadialGradient(px,py,0,px,py,s.r*4.5);
    rad.addColorStop(0,s.color);
    rad.addColorStop(1,s.color+"00");
    ctx.globalAlpha=Math.min(1,glow);
    ctx.fillStyle=rad;
    ctx.beginPath();ctx.arc(px,py,s.r*4.5,0,Math.PI*2);ctx.fill();
  }

  ctx.globalAlpha=1;flash*=.95;
  if(!calm)requestAnimationFrame(draw);
}
addEventListener("resize",()=>{size();if(calm)draw(0)});

let armed;
$("#reset").onclick=e=>{
  const b=e.target, off=()=>{clearTimeout(armed);armed=null;b.classList.remove("arm");b.textContent="Uus mäng"};
  if(!armed){b.classList.add("arm");b.textContent="Klõpsa uuesti tühjendamiseks";armed=setTimeout(off,3000);return}
  off();answers={};refresh();$("#list").scrollTop=0;
};

async function start(){layout=await pywebview.api.layout();build();size();draw(0);await document.fonts.ready;refresh()}
addEventListener("pywebviewready",start);
</script></body></html>
"""


def main():
    try:
        import webview
    except ImportError:
        raise SystemExit("Akna teek puudub. Käivita:  pip install pywebview")
    webview.create_window("Bioglow punktitabel", html=HTML, js_api=Api(), width=1600, height=900,
                          min_size=(900, 600), background_color="#071412")
    webview.start()


if __name__ == "__main__":
    main()