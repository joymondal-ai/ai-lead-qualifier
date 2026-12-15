"""FastAPI app: lead intake API, embeddable widget, admin dashboard and CSV export."""

import csv
import hmac
import io
import logging
import time
from collections import defaultdict, deque
from pathlib import Path

from fastapi import BackgroundTasks, FastAPI, HTTPException, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import HTMLResponse, JSONResponse, Response
from fastapi.staticfiles import StaticFiles
from pydantic import ValidationError

from . import pages
from .config import settings
from .models import LeadIn
from .notify import notify
from .qualifier import qualify
from .storage import lead_to_flat_dict, list_leads, save_lead

logging.basicConfig(level=logging.INFO)

app = FastAPI(title="AI Lead Qualifier", version="1.0.0")
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.allowed_origins,
    allow_methods=["GET", "POST"],
    allow_headers=["Content-Type"],
)
STATIC_DIR = Path(__file__).resolve().parent.parent / "static"
app.mount("/static", StaticFiles(directory=STATIC_DIR), name="static")

# --- simple per-IP rate limit, so a bot can't burn your AI budget -----------------
RATE_LIMIT, RATE_WINDOW = 5, 60.0
_hits: dict[str, deque] = defaultdict(deque)


def _rate_limited(ip: str) -> bool:
    now = time.monotonic()
    window = _hits[ip]
    while window and now - window[0] > RATE_WINDOW:
        window.popleft()
    if len(window) >= RATE_LIMIT:
        return True
    window.append(now)
    return False


def _require_admin(request: Request) -> None:
    if not settings.admin_token:
        raise HTTPException(403, "Set ADMIN_TOKEN in your environment to enable the dashboard.")
    given = request.headers.get("x-admin-token") or request.query_params.get("token") or ""
    if not hmac.compare_digest(given, settings.admin_token):
        raise HTTPException(401, "Invalid or missing admin token.")


# --- routes -------------------------------------------------------------------------
@app.get("/", response_class=HTMLResponse)
def demo_page() -> str:
    return pages.demo_page(settings.business_name)


@app.get("/health")
def health() -> dict:
    return {"status": "ok", "ai_enabled": settings.ai_enabled}


@app.post("/api/leads")
async def create_lead(request: Request, background: BackgroundTasks):
    content_type = request.headers.get("content-type", "")
    if content_type.startswith("application/json"):
        payload = await request.json()
    else:  # plain HTML <form> posts work too
        payload = dict(await request.form())
    if not isinstance(payload, dict):
        raise HTTPException(400, "Expected a JSON object")

    # Honeypot: real people never fill the hidden "hp" field; bots usually do.
    if payload.pop("hp", ""):
        return {"ok": True}

    client_ip = request.client.host if request.client else "unknown"
    if _rate_limited(client_ip):
        raise HTTPException(429, "Too many submissions, please try again in a minute.")

    try:
        lead = LeadIn.model_validate(payload)
    except ValidationError as exc:
        return JSONResponse(status_code=422, content={"ok": False, "errors": exc.errors(include_url=False, include_context=False)})

    qualification, engine = qualify(lead)
    item = save_lead(lead, qualification, engine)
    background.add_task(notify, item)
    # The visitor only gets a thank-you; scores stay internal.
    return {"ok": True, "id": item.id}


@app.get("/api/leads")
def get_leads(request: Request, tier: str | None = None, limit: int = 200):
    _require_admin(request)
    return [lead_to_flat_dict(item) for item in list_leads(limit=min(limit, 1000), tier=tier)]


@app.get("/api/leads.csv")
def export_csv(request: Request):
    _require_admin(request)
    rows = [lead_to_flat_dict(item) for item in list_leads(limit=10000)]
    buffer = io.StringIO()
    if rows:
        writer = csv.DictWriter(buffer, fieldnames=list(rows[0].keys()))
        writer.writeheader()
        writer.writerows(rows)
    return Response(
        buffer.getvalue(),
        media_type="text/csv",
        headers={"Content-Disposition": 'attachment; filename="leads.csv"'},
    )


@app.get("/dashboard", response_class=HTMLResponse)
def dashboard(request: Request, tier: str | None = None) -> str:
    _require_admin(request)
    token = request.query_params.get("token", "")
    return pages.dashboard_page(list_leads(limit=500, tier=tier), token, tier, settings.ai_enabled)
