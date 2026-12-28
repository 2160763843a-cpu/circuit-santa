# 🎅 Circuit Santa — Ugly Sweater PCB Review Agent

Built for **Fly.io Hack-mas 2026** (Dec 26 – Jan 1).

Circuit Santa lives on a **Fly.io Sprite** and reviews your PCB like a
naughty-or-nice list: paste a board description, BOM, or layout sins, and he
returns a candy-cane score, top risks (power / thermal / EMI / layout), and
concrete fixes — all wrapped in the world's ugliest Christmas sweater
(Comic Sans, blinking lights, clashing red/green stripes).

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
