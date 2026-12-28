#!/usr/bin/env python3
"""Circuit Santa: an ugly-sweater PCB review agent living on a Fly.io Sprite.
Uses a Sprites connector (managed OpenRouter) via the gateway; no API key on the Sprite.
Now with 300% more tackiness: snowfall, marquee, jingle bells, naughty-list certificates."""
import json, os, re, time, urllib.request, urllib.error
SCORES=os.path.expanduser('~/circuit-santa/scores.json')
from http.server import BaseHTTPRequestHandler, HTTPServer

GATEWAY = os.environ.get("OPENROUTER_GATEWAY",
    "http://sprite.internal/v1/gateway/openrouter/CiKTOMeAxIePPPj1ifmUuQ")
MODEL = os.environ.get("MODEL", "openrouter/free")
GH_GATEWAY = os.environ.get("GITHUB_GATEWAY",
    "http://sprite.internal/v1/gateway/github/aTItOXq2lC2YxQx8UazWkw")
GH_REPO = os.environ.get("GITHUB_REPO", "2160763843a-cpu/circuit-santa")

PAGE = r"""<!doctype html><html><head><meta charset=utf-8>
<title>🎅 Circuit Santa's Ugly Sweater PCB Review 🎄</title>
<style>
body{font-family:'Comic Sans MS','Comic Neue',cursive;background:repeating-linear-gradient(45deg,#7a0c0c 0 60px,#0c5a1e 60px 120px);color:#fff;text-align:center;margin:0;padding:20px;overflow-x:hidden;cursor:url("data:image/svg+xml,<svg xmlns='http://www.w3.org/2000/svg' width='32' height='32'><text y='24' font-size='24'>🎄</text></svg>"),auto}
h1{color:#ffe600;text-shadow:3px 3px #f0f,-2px -2px #0ff;font-size:48px;margin:8px;animation:wobble 2s infinite alternate}
@keyframes wobble{from{transform:rotate(-1.5deg) scale(1)}to{transform:rotate(1.5deg) scale(1.04)}}
.lights{font-size:28px;letter-spacing:8px;animation:blink 1s infinite alternate}
@keyframes blink{from{opacity:1;filter:hue-rotate(0)}to{opacity:.3;filter:hue-rotate(180deg)}}
marquee{background:#ffe600;color:#c00;font-weight:bold;font-size:20px;border:4px dashed #0f0;padding:6px}
.card{background:#fff8dc;color:#222;border:8px dashed #f0f;border-radius:24px;max-width:760px;margin:20px auto;padding:24px;box-shadow:12px 12px 0 #0ff,-12px -12px 0 #ffe600}
textarea{width:95%;height:110px;font-family:'Comic Sans MS';font-size:16px;background:#eaffea;border:3px dotted red}
button{background:#f00;color:#ffe600;font-size:22px;font-family:'Comic Sans MS';border:5px dotted #0f0;border-radius:16px;padding:10px 22px;cursor:pointer;margin:4px}
button:hover{transform:scale(1.06) rotate(-1deg)}
.preset{background:#0c5a1e;font-size:15px;padding:6px 12px}
#out{white-space:pre-wrap;text-align:left;font-size:17px;margin-top:18px;background:#fff;border:4px solid #0c5a1e;border-radius:14px;padding:14px;display:none}
#meter{font-size:30px;letter-spacing:2px;margin-top:10px}
.snow{position:fixed;top:-10px;pointer-events:none;animation:fall linear infinite;z-index:9}
@keyframes fall{to{transform:translateY(110vh) rotate(360deg)}}
.counter{background:#000;color:#0f0;font-family:monospace;display:inline-block;padding:4px 12px;border:2px inset #888}
</style></head><body>
<div class=lights>🔴🟢🔵🟡🔴🟢🔵🟡🔴🟢🔵🟡</div>
<h1>🎅 Circuit Santa 🎄</h1>
<marquee>★ HO HO HO ★ NOW REVIEWING PCBs IN 4K UGLY-SWEATER VISION ★ NO DECOUPLING CAP LEFT BEHIND ★ SANTA SEES YOUR GROUND LOOPS ★</marquee>
<p><b>HO HO HO!</b> Paste your PCB project, BOM, or layout sins. Santa checks your board
like a naughty-or-nice list: power, thermal, EMI, layout. Ugly sweater guaranteed.
Good advice also guaranteed. Certificate included, dignity optional.</p>
<div class=card>
<div>Try a classic sin:
<button class=preset onclick="fill(0)">🔥 Hot LDO</button>
<button class=preset onclick="fill(1)">📡 Crystal Chaos</button>
<button class=preset onclick="fill(2)">⚡ USB-C Oopsie</button>
<button class=preset onclick="fill(3)">🛸 Mystery Board</button></div>
<input id=bname placeholder="Board name for the leaderboard (optional)" style="width:95%;font-family:'Comic Sans MS';font-size:16px;background:#fff0f6;border:3px dotted green;padding:6px"><br><br>
<label style="background:#ffe600;color:#c00;border:4px dashed #0c5a1e;border-radius:12px;padding:8px 14px;cursor:pointer;display:inline-block">📂 Upload BOM / netlist (.csv .txt .net)<input type=file id=file accept=".csv,.txt,.net,.bom" style="display:none"></label><br><br>
<textarea id=inp placeholder="e.g. STM32 board, LDO getting hot, no ground plane under the crystal, USB-C with 5.1k CC resistors..."></textarea><br>
<button onclick=go()>🎁 Review My Board, Santa!</button>
<button onclick=jingle()>🔔 Jingle Bells</button>
<div id=meter></div>
<div id=out></div>
<div id=certwrap style="display:none;margin-top:14px">
<canvas id=cert width=680 height=420 style="max-width:100%;border:6px ridge gold"></canvas><br>
<button onclick=dl()>⬇️ Download Certificate</button><button onclick=share()>🐦 Share on X</button><button onclick=issue()>🐙 File as GitHub Issue</button><div id=issuelink></div></div>
</div>
<div class=card><h2 style="color:#c00;margin:4px">🏆 Naughtiest Boards This Season 🏆</h2><div id=board style="text-align:left;font-size:18px">Loading the naughty list...</div></div>
<div class=lights>🟡🔵🟢🔴🟡🔵🟢🔴🟡🔵🟢🔴</div>
<p>Built for Fly.io Hack-mas 🎄 Running on a Sprite, brain via Sprites connector (no keys on the Sprite!)<br>
<span class=counter>VISITOR № 0001337</span> <span class=counter>BEST VIEWED AT 800×600</span></p>
<script>
const sins=[
"STM32F103 board, AMS1117 regulator gets hot at 5V in, crystal routed across a split ground plane, no decoupling caps near the MCU, USB-C with 5.1k CC resistors",
"ESP32 board, 40MHz crystal with long traces next to a switching regulator, antenna keepout full of copper pour, ground plane split under the RF path",
"USB-C PD board, CC resistors missing, VBUS routed on a thin 6mil trace, no ESD protection, connector shield floating",
"A mystery board: one MCU, three voltage rails, a buck converter with the feedback trace hugging the inductor, and a ground pour connected by a single via"];
function fill(i){document.getElementById('inp').value=sins[i];}
for(let i=0;i<40;i++){const s=document.createElement('div');s.className='snow';
s.textContent=['❄','🎄','⭐','🔴','🟢'][i%5];s.style.left=Math.random()*100+'vw';
s.style.fontSize=(12+Math.random()*22)+'px';s.style.animationDuration=(6+Math.random()*8)+'s';
s.style.animationDelay=(-Math.random()*10)+'s';document.body.appendChild(s);}
function jingle(){const ctx=new(window.AudioContext||webkitAudioContext)();
const notes=[659,659,659,659,659,659,659,784,523,587,659,698,698,698,698,659,659,659,659,587,587,659,587,784];
notes.forEach((f,i)=>{const o=ctx.createOscillator(),g=ctx.createGain();o.type='triangle';
o.frequency.value=f;g.gain.setValueAtTime(.18,ctx.currentTime+i*.22);
g.gain.exponentialRampToValueAtTime(.001,ctx.currentTime+i*.22+.2);
o.connect(g).connect(ctx.destination);o.start(ctx.currentTime+i*.22);o.stop(ctx.currentTime+i*.22+.22);});}
let lastScore=null,lastVerdict='';
async function go(){const o=document.getElementById('out');o.style.display='block';
o.textContent='🎅 Santa is squinting at your board through tinsel... (first wake-up can take a minute, he naps between reviews)';
document.getElementById('meter').textContent='';
const r=await fetch('/review',{method:'POST',headers:{'Content-Type':'application/json'},
body:JSON.stringify({board:document.getElementById('inp').value,name:document.getElementById('bname').value})});
const d=await r.json();o.textContent=d.review;lastReview=d.review;
const m=d.review.match(/(\d+(?:\.\d+)?)\s*\/\s*10/);
lastScore=m?Math.round(parseFloat(m[1])):null;
lastVerdict=/nice/i.test(d.review)&&!/naughty/i.test(d.review.split(/nice/i)[0])?'NICE':'NAUGHTY';
if(lastScore!==null){document.getElementById('meter').textContent=
'🍬'.repeat(lastScore)+'⬜'.repeat(10-lastScore)+' '+lastScore+'/10 candy canes';}
drawCert();loadBoard();}
function drawCert(){const c=document.getElementById('cert'),x=c.getContext('2d');
x.fillStyle='#fff8dc';x.fillRect(0,0,680,420);
x.strokeStyle='#c00';x.lineWidth=10;x.setLineDash([18,12]);x.strokeRect(14,14,652,392);
x.setLineDash([]);x.textAlign='center';x.fillStyle='#0c5a1e';
x.font='bold 34px "Comic Sans MS"';x.fillText('🎅 OFFICIAL SANTA CERTIFICATE 🎄',340,70);
x.fillStyle='#c00';x.font='bold 52px "Comic Sans MS"';
x.fillText(lastVerdict==='NICE'?'★ NICE LIST ★':'✖ NAUGHTY LIST ✖',340,150);
x.fillStyle='#222';x.font='24px "Comic Sans MS"';
x.fillText(lastScore!==null?('Candy-cane score: '+lastScore+' / 10'):'Candy-cane score: classified',340,210);
x.font='20px "Comic Sans MS"';
x.fillText('This board was reviewed by Circuit Santa,',340,260);
x.fillText('wearer of the ugliest sweater at the North Pole.',340,292);
x.font='italic 22px "Comic Sans MS"';x.fillStyle='#f0f';
x.fillText('~ Santa (Sprite Division) ~',340,355);
document.getElementById('certwrap').style.display='block';}
document.getElementById('file').addEventListener('change',e=>{const f=e.target.files[0];if(!f)return;
const r=new FileReader();r.onload=()=>{document.getElementById('inp').value=
'Uploaded file: '+f.name+'\n'+String(r.result).slice(0,3500);
if(!document.getElementById('bname').value)document.getElementById('bname').value=f.name;};
r.readAsText(f);});
function share(){const t='🎅 Circuit Santa judged my PCB: '+(lastVerdict||'')+' '+(lastScore!==null?lastScore+'/10 candy canes':'')+'! Get your board reviewed by the ugliest sweater at the North Pole: https://circuit-santa-capf6.sprites.app @flydotio #Hackmas';
window.open('https://x.com/intent/post?text='+encodeURIComponent(t),'_blank');}
async function loadBoard(){try{const r=await fetch('/leaderboard');const d=await r.json();
document.getElementById('board').innerHTML=d.length?d.map((e,i)=>
(i+1)+'. '+(e.score<=3?'😈':e.score>=8?'😇':'🎄')+' <b>'+e.name.replace(/</g,'&lt;')+'</b> — '+e.score+'/10 candy canes ('+e.verdict+')').join('<br>')
:'No boards judged yet. Be the first sinner!';}catch(e){}}
loadBoard();
let lastReview='';
async function issue(){const el=document.getElementById('issuelink');el.textContent='🎅 Filing with the elves...';
const r=await fetch('/issue',{method:'POST',headers:{'Content-Type':'application/json'},
body:JSON.stringify({name:document.getElementById('bname').value,review:lastReview})});
const d=await r.json();el.innerHTML=d.url?('✅ Issue filed: <a href="'+d.url+'" target=_blank>'+d.url+'</a>'):('❌ '+d.error);}
function dl(){const a=document.createElement('a');a.download='circuit-santa-certificate.png';
a.href=document.getElementById('cert').toDataURL('image/png');a.click();}
</script></body></html>"""

def review(board):
    prompt = ("You are Circuit Santa, a jolly but brutally competent PCB design reviewer "
        "wearing the world's ugliest Christmas sweater. Review this board/project. "
        "Start with exactly one line: 'VERDICT: NAUGHTY' or 'VERDICT: NICE', then "
        "'SCORE: X/10 candy canes'. Then: top risks (power/thermal/EMI/layout/signal "
        "integrity), concrete fixes with numbers where possible, a one-line ugly-sweater "
        "rating of the board's aesthetics, and one Christmas pun. "
        "Be funny, be specific, keep it under 300 words.\n\nBoard:\n" + board[:4000])
    req = urllib.request.Request(GATEWAY + "/v1/chat/completions",
        data=json.dumps({"model": MODEL,
            "messages": [{"role": "user", "content": prompt}]}).encode(),
        headers={"Content-Type": "application/json"})
    try:
        with urllib.request.urlopen(req, timeout=90) as r:
            d = json.load(r)
        return d["choices"][0]["message"]["content"]
    except Exception as e:
        return ("VERDICT: NAUGHTY\nSCORE: 3/10 candy canes\n"
                "🎅 HO HO—*cough* Santa's connector is snowed in (%s). "
                "Fallback wisdom: check your decoupling caps, mind your ground returns, "
                "and never route a crystal like it's a Christmas light string." % e)

class H(BaseHTTPRequestHandler):
    def do_GET(self):
        if self.path.startswith("/leaderboard"):
            try: data=json.load(open(SCORES))
            except Exception: data=[]
            data=sorted(data,key=lambda e:e["score"])[:10]
            body=json.dumps(data).encode()
            self.send_response(200); self.send_header("Content-Type","application/json")
            self.end_headers(); self.wfile.write(body); return
        self.send_response(200); self.send_header("Content-Type", "text/html; charset=utf-8")
        self.end_headers(); self.wfile.write(PAGE.encode())
    def do_POST(self):
        n = int(self.headers.get("Content-Length", 0))
        if self.path.startswith("/issue"):
            try: req=json.loads(self.rfile.read(n))
            except Exception: req={}
            title="🎅 Santa review: "+(req.get("name") or "Mystery Board")[:60]
            payload=json.dumps({"title":title,"body":(req.get("review") or "")+
                "\n\n---\nFiled by Circuit Santa on a Fly.io Sprite via the GitHub Sprites connector (no token on the Sprite)."}).encode()
            r=urllib.request.Request(GH_GATEWAY+"/repos/"+GH_REPO+"/issues",
                data=payload,headers={"Content-Type":"application/json","Accept":"application/vnd.github+json"})
            try:
                with urllib.request.urlopen(r,timeout=30) as resp: d=json.load(resp)
                out={"url":d.get("html_url","")}
            except Exception as e: out={"error":str(e)}
            body=json.dumps(out).encode()
            self.send_response(200); self.send_header("Content-Type","application/json")
            self.end_headers(); self.wfile.write(body); return
        try:
            req=json.loads(self.rfile.read(n)); board=req.get("board",""); name=(req.get("name") or "Mystery Board")[:60]
        except Exception: board=""; name="Mystery Board"
        text=review(board or "a mystery board with no description")
        m=re.search(r"(\d+(?:\.\d+)?)\s*/\s*10",text)
        if m:
            try: data=json.load(open(SCORES))
            except Exception: data=[]
            data.append({"name":name,"score":round(float(m.group(1))),
                "verdict":"NICE" if "VERDICT: NICE" in text else "NAUGHTY","t":int(time.time())})
            try: json.dump(data[-200:],open(SCORES,"w"))
            except Exception: pass
        body = json.dumps({"review": text}).encode()
        self.send_response(200); self.send_header("Content-Type", "application/json")
        self.end_headers(); self.wfile.write(body)
    def log_message(self, *a): pass

if __name__ == "__main__":
    HTTPServer(("0.0.0.0", int(os.environ.get("PORT", "8080"))), H).serve_forever()
