# 🎅 Circuit Santa — Ugly Sweater PCB Review Agent

Built for **Fly.io Hack-mas 2026** (Dec 26 – Jan 1).

Circuit Santa lives on a **Fly.io Sprite** and reviews your PCB like a
naughty-or-nice list: paste a board description, BOM, or layout sins, and he
returns a candy-cane score, top risks (power / thermal / EMI / layout), and
concrete fixes — all wrapped in the world's ugliest Christmas sweater
(Comic Sans, blinking lights, clashing red/green stripes).

**Live demo:** https://circuit-santa-capf6.sprites.app
(first hit after idle can take a minute — Santa naps between reviews)

## Features (300% more tackiness)

- 🎄 Snowfall of trees, stars and baubles; wobbling rainbow-shadow title;
  scrolling `<marquee>`; fake visitor counter; "best viewed at 800×600"
- 🔥 One-click classic sins: Hot LDO, Crystal Chaos, USB-C Oopsie, Mystery Board
- 🍬 Candy-cane score meter (🍬🍬⬜⬜…) parsed from Santa's verdict
- 📜 Downloadable official Naughty/Nice List certificate (PNG, gold ridge border)
- 🔔 A working Jingle Bells button (WebAudio, no audio files)
- 🎅 Verdict format: `VERDICT: NAUGHTY/NICE`, `SCORE: X/10 candy canes`,
  top risks, fixes with numbers, ugly-sweater aesthetic rating, one pun

Example verdict for an ESP32 board with the crystal next to a buck converter
and copper in the antenna keepout: **NAUGHTY, 2/10 candy canes** — "switching
ripple will inject jitter into the 40 MHz clock… move the buck ≥15 mm away,
remove ALL copper from the keepout on every layer."

## How it works

- **Sprite**: the agent is a single-file Python HTTP service (`agent.py`,
  stdlib only) registered as the Sprite's `http` service on port 8080.
- **Sprites connector**: its brain is a managed **OpenRouter** connector.
  The Sprite calls `http://sprite.internal/v1/gateway/openrouter/<id>/v1/chat/completions`
  with **no API key on the Sprite** — the gateway attaches the credential.
  It uses the `openrouter/free` model route, so it costs $0 to run.
- `GET /` serves the ugly-sweater page; `POST /review {"board": "..."}`
  returns `{"review": "..."}`.

## Run it

```bash
fly sprites create circuit-santa
# copy agent.py into the Sprite, then register the service:
sprite-env service register http --port 8080 -- python3 agent.py
```

In the dashboard, enable the managed OpenRouter connector and grant it to
your Sprite (connectors are deny-by-default). Set `OPENROUTER_GATEWAY` to
your connector's gateway URL if it differs.
- 📂 Upload a real BOM / netlist (.csv/.txt/.net) — Santa reads your actual
  component list and calls out what's missing (e.g. zero decoupling caps)
- 🏆 Persistent "Naughtiest Boards This Season" leaderboard, stored on the
  Sprite's disk (`scores.json`), lowest candy-cane scores first
- 🐦 One-click share of your verdict + certificate to X
- 🐙 **Second connector: GitHub** (OAuth, granted to this Sprite by name
  prefix) — one click files Santa's review as a GitHub Issue on this repo,
  via `http://sprite.internal/v1/gateway/github/<id>/repos/.../issues`.
  Still zero tokens on the Sprite.
