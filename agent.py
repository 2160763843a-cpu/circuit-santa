#!/usr/bin/env python3
"""Circuit Santa: an ugly-sweater PCB review agent living on a Fly.io Sprite.
Uses a Sprites connector (managed OpenRouter) via the gateway; no API key on the Sprite."""
import json, os, urllib.request, urllib.error
from http.server import BaseHTTPRequestHandler, HTTPServer

GATEWAY = os.environ.get("OPENROUTER_GATEWAY",
    "http://sprite.internal/v1/gateway/openrouter/CiKTOMeAxIePPPj1ifmUuQ")
MODEL = os.environ.get("MODEL", "openrouter/free")

PAGE = """<!doctype html><html><head><meta charset=utf-8>
<title>🎅 Circuit Santa's Ugly Sweater PCB Review 🎄</title>
<style>
body{font-family:'Comic Sans MS',cursive;background:repeating-linear-gradient(45deg,#7a0c0c 0 60px,#0c5a1e 60px 120px);color:#fff;text-align:center;margin:0;padding:20px}
h1{color:#ffe600;text-shadow:3px 3px #f0f;font-size:42px}
.lights{font-size:28px;letter-spacing:8px;animation:blink 1s infinite alternate}
@keyframes blink{from{opacity:1}to{opacity:.25}}
.card{background:#fff8dc;color:#222;border:8px dashed #f0f;border-radius:24px;max-width:720px;margin:20px auto;padding:24px;box-shadow:12px 12px 0 #0ff}
textarea{width:95%;height:110px;font-family:'Comic Sans MS';font-size:16px;background:#eaffea}
button{background:#f00;color:#ffe600;font-size:24px;font-family:'Comic Sans MS';border:5px dotted #0f0;border-radius:16px;padding:12px 28px;cursor:pointer}
#out{white-space:pre-wrap;text-align:left;font-size:17px;margin-top:18px}
</style></head><body>
<div class=lights>🔴🟢🔵🟡🔴🟢🔵🟡🔴🟢🔵🟡</div>
<h1>🎅 Circuit Santa 🎄</h1>
<p><b>HO HO HO!</b> Paste your PCB project description, BOM, or layout sins.
Santa checks your board like a naughty-or-nice list: power, thermal, EMI, layout.
Ugly sweater guaranteed. Good advice also guaranteed.</p>
<div class=card>
<textarea id=inp placeholder="e.g. STM32 board, LDO getting hot, no ground plane under the crystal, USB-C with 5.1k CC resistors..."></textarea><br><br>
<button onclick=go()>🎁 Review My Board, Santa!</button>
<div id=out></div></div>
<div class=lights>🟡🔵🟢🔴🟡🔵🟢🔴🟡🔵🟢🔴</div>
<p>Built for Fly.io Hack-mas 🎄 Running on a Sprite, brain via Sprites connector (no keys on the Sprite!)</p>
<script>
async function go(){const o=document.getElementById('out');o.textContent='🎅 Santa is squinting at your board through tinsel...';
const r=await fetch('/review',{method:'POST',headers:{'Content-Type':'application/json'},
body:JSON.stringify({board:document.getElementById('inp').value})});
const d=await r.json();o.textContent=d.review;}
</script></body></html>"""

def review(board):
    prompt = ("You are Circuit Santa, a jolly but brutally competent PCB design reviewer "
        "wearing the world's ugliest Christmas sweater. Review this board/project. "
        "Give: 1) Naughty-or-Nice verdict with a score out of 10 candy canes, "
        "2) top risks (power/thermal/EMI/layout/signal integrity), "
        "3) concrete fixes with numbers where possible, 4) one Christmas pun. "
        "Be funny, be specific, keep it under 300 words.\n\nBoard:\n" + board[:4000])
    req = urllib.request.Request(GATEWAY + "/v1/chat/completions",
        data=json.dumps({"model": MODEL,
            "messages": [{"role": "user", "content": prompt}]}).encode(),
        headers={"Content-Type": "application/json"})
    try:
        with urllib.request.urlopen(req, timeout=60) as r:
            d = json.load(r)
        return d["choices"][0]["message"]["content"]
    except Exception as e:
        return ("🎅 HO HO—*cough* Santa's connector is snowed in (%s). "
                "Fallback wisdom: check your decoupling caps, mind your ground returns, "
                "and never route a crystal like it's a Christmas light string." % e)

class H(BaseHTTPRequestHandler):
    def do_GET(self):
        self.send_response(200); self.send_header("Content-Type", "text/html; charset=utf-8")
        self.end_headers(); self.wfile.write(PAGE.encode())
    def do_POST(self):
        n = int(self.headers.get("Content-Length", 0))
        try: board = json.loads(self.rfile.read(n)).get("board", "")
        except Exception: board = ""
        body = json.dumps({"review": review(board or "a mystery board with no description")}).encode()
        self.send_response(200); self.send_header("Content-Type", "application/json")
        self.end_headers(); self.wfile.write(body)
    def log_message(self, *a): pass

if __name__ == "__main__":
    HTTPServer(("0.0.0.0", int(os.environ.get("PORT", "8080"))), H).serve_forever()
