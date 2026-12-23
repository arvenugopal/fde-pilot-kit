"""HTTP service for a pilot. One container, one pilot folder.

Endpoints: GET /healthz, GET / (a plain test page), POST /ask | /extract | /chat | /analyze
depending on the app. Put the service behind the cloud's identity-aware front door or an
API gateway; it does no user authentication of its own.
"""

import html
import os

from .apps import build_app
from .config import load

ROUTES = {"docqa": "ask", "extractor": "extract", "support": "chat", "analyst": "analyze"}
FIELD = {"docqa": "question", "extractor": "document", "support": "message", "analyst": "question"}


def create_app(pilot_dir=None):
    from fastapi import FastAPI, HTTPException, Request
    from fastapi.responses import HTMLResponse

    pilot = load(pilot_dir or os.environ.get("FDE_PILOT", "."))
    app_impl = build_app(pilot)
    route, field = ROUTES[pilot.app], FIELD[pilot.app]
    api = FastAPI(title=f"fde pilot: {pilot.name}", version="0.1.0")

    @api.get("/healthz")
    def healthz():
        return {"status": "ok", "pilot": pilot.name, "app": pilot.app, "model": app_impl.llm.label}

    @api.post(f"/{route}")
    async def handle(request: Request):
        body = await request.json()
        value = body.get(field)
        if not isinstance(value, str) or not value.strip():
            raise HTTPException(422, f"send JSON with a non-empty '{field}'")
        if len(value) > 50_000:
            raise HTTPException(413, "request too large")
        user = request.headers.get("x-user-id", "anonymous")[:80]
        res = app_impl.run(value, user=user)
        out = res.to_dict()
        out["guard"] = {k: v for k, v in out["guard"].items() if k != "masked_input"}
        return out

    @api.get("/", response_class=HTMLResponse)
    def page():
        name = html.escape(pilot.name)
        return f"""<!doctype html><html><head><meta charset="utf-8"><title>{name}</title>
<style>body{{font:15px system-ui;max-width:760px;margin:40px auto;padding:0 16px}}textarea{{width:100%;height:120px}}
pre{{white-space:pre-wrap;background:#f4f4f4;padding:12px}}</style></head><body>
<h1>{name}</h1><p>App: {pilot.app}. Model: {html.escape(app_impl.llm.label)}.</p>
<textarea id="q" placeholder="Type here"></textarea><p><button onclick="go()">Send</button></p><pre id="out"></pre>
<script>
async function go(){{
  const r = await fetch('/{route}', {{method:'POST', headers:{{'content-type':'application/json'}},
    body: JSON.stringify({{'{field}': document.getElementById('q').value}})}});
  document.getElementById('out').textContent = JSON.stringify(await r.json(), null, 2);
}}
</script></body></html>"""

    return api
