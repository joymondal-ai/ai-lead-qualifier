# AI Lead Qualifier

**Stop losing deals in your inbox.** Every lead from your website is captured, scored by AI (0-100), sorted into *hot / warm / cold / spam*, pushed to Slack or your CRM, and comes with a personal follow-up email draft ready to send.

![Python](https://img.shields.io/badge/Python-3.10+-3776AB?logo=python&logoColor=white)
![FastAPI](https://img.shields.io/badge/FastAPI-009688?logo=fastapi&logoColor=white)
![Claude](https://img.shields.io/badge/AI-Claude-D97757)
![License](https://img.shields.io/badge/license-MIT-green)

---

## The problem

Most businesses answer web leads hours or days late, and treat a $20k project the same as a spam bot. Sales teams waste time on bad leads while hot buyers go cold.

## What this does

| Step | What happens |
|---|---|
| 1. Capture | A drop-in form (one `<script>` tag) works on any site: WordPress, Webflow, Shopify, Wix, custom |
| 2. Qualify | Claude reads the lead against **your** offer and ideal customer, scores 0-100 and explains why |
| 3. Route | Hot leads go straight to Slack / Zapier / Make / n8n / your CRM through one webhook |
| 4. Follow up | A personal follow-up email is drafted for every lead (never sent automatically) |
| 5. Review | A private dashboard with filters and CSV export |

```mermaid
flowchart LR
    A[Website form<br/>lead-widget.js] -->|POST /api/leads| B[FastAPI]
    B --> C{Claude AI<br/>score + draft}
    C --> D[(SQLite)]
    C -->|score >= threshold| E[Webhook<br/>Slack / CRM / Zapier]
    D --> F[Dashboard + CSV]
```

**Built for real use:** spam honeypot, per-IP rate limiting (protects your AI budget), prompt-injection-aware prompt, HTML-escaped dashboard, token-protected admin, and a rule-based fallback so lead capture never stops, even with no API key or if the AI is down.

## Quick start (2 minutes)

```bash
git clone https://github.com/joymondal-ai/ai-lead-qualifier.git
cd ai-lead-qualifier
python -m venv .venv && source .venv/bin/activate   # Windows: .venv\Scripts\activate
pip install -r requirements.txt
cp .env.example .env        # then edit BUSINESS_NAME, ADMIN_TOKEN, ANTHROPIC_API_KEY
uvicorn app.main:app --reload
```

- Demo form: <http://localhost:8000>
- Dashboard: <http://localhost:8000/dashboard?token=YOUR_ADMIN_TOKEN>

No API key yet? It still works: leads are scored with built-in rules until you add `ANTHROPIC_API_KEY`.

### Docker

```bash
docker build -t ai-lead-qualifier .
docker run -p 8000:8000 --env-file .env -v leads-data:/data ai-lead-qualifier
```

Deploys as-is to Render, Railway, Fly.io, a VPS or any Docker host.

## Add the form to any website

```html
<div id="lead-form"></div>
<script src="https://YOUR-SERVER/static/lead-widget.js"
        data-target="#lead-form"
        data-endpoint="https://YOUR-SERVER/api/leads"
        data-color="#4f46e5"></script>
```

Already have a form? Post JSON (or a normal HTML form) to `POST /api/leads` with `name`, `email`, `message` and optional `company`, `website`, `phone`, `budget`, `timeline`, `source`.

## Configuration

All settings live in `.env` (see [.env.example](.env.example)):

| Variable | Purpose |
|---|---|
| `ANTHROPIC_API_KEY` | Enables AI scoring and email drafts |
| `BUSINESS_NAME`, `BUSINESS_OFFER`, `IDEAL_CUSTOMER` | What the AI scores against: describe your business in plain English |
| `SENDER_NAME`, `BOOKING_LINK` | Used in follow-up drafts |
| `WEBHOOK_URL`, `NOTIFY_MIN_SCORE` | Where to send good leads, and the minimum score |
| `ADMIN_TOKEN` | Protects the dashboard, JSON and CSV endpoints |
| `ALLOWED_ORIGINS` | Sites allowed to embed the form |
| `CLAUDE_MODEL`, `CLAUDE_EFFORT` | Model and effort level (defaults: `claude-opus-5-5`, `low`) |

## API

| Method | Path | Auth | Description |
|---|---|---|---|
| `POST` | `/api/leads` | public | Submit a lead |
| `GET` | `/api/leads?tier=hot` | admin token | Leads as JSON |
| `GET` | `/api/leads.csv` | admin token | CSV export for Excel / Sheets / CRM import |
| `GET` | `/dashboard` | admin token | Web dashboard |
| `GET` | `/health` | public | Health check |

Admin token goes in the `X-Admin-Token` header or `?token=` query string.

## Tests

```bash
pip install pytest httpx
pytest -q
```

## Ideas to extend

- Push straight into HubSpot, Pipedrive, Salesforce or GoHighLevel
- Auto-send the follow-up after human approval in Slack
- Lead enrichment (company size, LinkedIn, tech stack)
- WhatsApp / SMS alerts for hot leads

---

## Need this set up for your business?

**[AI Xperts Hub](https://aixpertshub.com)** is a video production studio for brands and agencies (AI video ads, motion graphics, product films and editing) with an AI automation team that builds systems like this one. We can install this for you, connect it to your CRM, tune the scoring to your sales process, and host it.

**[Get in touch at aixpertshub.com](https://aixpertshub.com)**

## License

MIT: free to use, modify and sell. See [LICENSE](LICENSE).
