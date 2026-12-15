"""Server-rendered HTML for the demo page and the admin dashboard (no build step)."""

from html import escape
from urllib.parse import quote

from .models import LeadOut

BASE_CSS = """
:root{--ink:#0f172a;--muted:#64748b;--line:#e2e8f0;--bg:#f8fafc;--brand:#4f46e5}
*{box-sizing:border-box}body{margin:0;font:15px/1.5 system-ui,-apple-system,Segoe UI,Roboto,sans-serif;color:var(--ink);background:var(--bg)}
.wrap{max-width:1100px;margin:0 auto;padding:32px 20px}
h1{font-size:28px;margin:0 0 4px}p.lead{color:var(--muted);margin:0 0 24px}
.card{background:#fff;border:1px solid var(--line);border-radius:14px;padding:24px}
.pill{display:inline-block;padding:2px 10px;border-radius:99px;font-size:12px;font-weight:600;text-transform:uppercase}
.hot{background:#fee2e2;color:#b91c1c}.warm{background:#fef3c7;color:#92400e}.cold{background:#e0f2fe;color:#075985}.spam{background:#f1f5f9;color:#475569}
table{width:100%;border-collapse:collapse;font-size:14px}th,td{text-align:left;padding:10px 8px;border-bottom:1px solid var(--line);vertical-align:top}
th{color:var(--muted);font-weight:600}details summary{cursor:pointer;color:var(--brand)}
pre{white-space:pre-wrap;background:var(--bg);padding:10px;border-radius:8px;font:13px/1.5 ui-monospace,Consolas,monospace}
.toolbar{display:flex;gap:8px;flex-wrap:wrap;margin:0 0 16px}.toolbar a{padding:6px 12px;border:1px solid var(--line);border-radius:8px;text-decoration:none;color:var(--ink);background:#fff}
.toolbar a.on{border-color:var(--brand);color:var(--brand)}.stats{display:flex;gap:12px;margin:0 0 16px;flex-wrap:wrap}
.stat{background:#fff;border:1px solid var(--line);border-radius:12px;padding:12px 16px;min-width:120px}.stat b{display:block;font-size:22px}
"""


def demo_page(business_name: str) -> str:
    name = escape(business_name)
    return f"""<!DOCTYPE html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>{name} - Contact</title><style>{BASE_CSS}</style></head>
<body><div class="wrap" style="max-width:640px">
<h1>Talk to {name}</h1>
<p class="lead">Tell us what you want to automate. This form is the embeddable widget from
<code>/static/lead-widget.js</code>: every submission is scored by AI and lands in the dashboard.</p>
<div class="card"><div id="lead-form"></div></div>
<p class="lead" style="margin-top:16px">Admin? Open <code>/dashboard?token=YOUR_ADMIN_TOKEN</code></p>
</div>
<script src="/static/lead-widget.js" data-target="#lead-form" data-endpoint="/api/leads"></script>
</body></html>"""


def _row(item: LeadOut) -> str:
    q, lead = item.qualification, item.lead
    reasons = "".join(f"<li>{escape(r)}</li>" for r in q.reasons)
    company = f"<br><small>{escape(lead.company)}</small>" if lead.company else ""
    extras = " &middot; ".join(
        escape(f"{label}: {value}")
        for label, value in (("Budget", lead.budget), ("Timeline", lead.timeline), ("Source", lead.source))
        if value
    )
    return f"""<tr>
<td><b>{q.score}</b><br><span class="pill {q.tier}">{q.tier}</span></td>
<td>{escape(lead.name)}{company}<br><a href="mailto:{escape(lead.email)}">{escape(lead.email)}</a></td>
<td>{escape(q.intent)}<br><small>{extras}</small>
<details><summary>Message &amp; reasons</summary><pre>{escape(lead.message)}</pre><ul>{reasons}</ul></details></td>
<td>{escape(q.next_action)}<details><summary>Follow-up draft</summary>
<pre><b>{escape(q.followup_subject)}</b>\n\n{escape(q.followup_body)}</pre></details></td>
<td><small>{escape(item.created_at.replace("T", " ")[:16])}<br>by {item.qualified_by}</small></td>
</tr>"""


def dashboard_page(leads: list[LeadOut], token: str, tier: str | None, ai_enabled: bool) -> str:
    t = quote(token)
    counts = {k: sum(1 for i in leads if i.qualification.tier == k) for k in ("hot", "warm", "cold", "spam")}
    tabs = [("All", None), ("Hot", "hot"), ("Warm", "warm"), ("Cold", "cold"), ("Spam", "spam")]
    toolbar = "".join(
        f'<a class="{"on" if tier == key else ""}" href="/dashboard?token={t}'
        f'{"&tier=" + key if key else ""}">{label}</a>'
        for label, key in tabs
    )
    toolbar += f'<a href="/api/leads.csv?token={t}">Export CSV</a>'
    stats = "".join(
        f'<div class="stat"><span class="pill {k}">{k}</span><b>{v}</b></div>' for k, v in counts.items()
    )
    rows = "".join(_row(i) for i in leads) or '<tr><td colspan="5">No leads yet.</td></tr>'
    engine = "Claude AI" if ai_enabled else "rule-based scoring (set ANTHROPIC_API_KEY for AI)"
    return f"""<!DOCTYPE html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<meta name="robots" content="noindex"><title>Lead Dashboard</title><style>{BASE_CSS}</style></head>
<body><div class="wrap"><h1>Lead Dashboard</h1><p class="lead">Scoring engine: {escape(engine)}</p>
<div class="stats">{stats}</div><div class="toolbar">{toolbar}</div>
<div class="card" style="padding:8px 16px;overflow-x:auto"><table>
<thead><tr><th>Score</th><th>Lead</th><th>Intent</th><th>Next step</th><th>Received</th></tr></thead>
<tbody>{rows}</tbody></table></div></div></body></html>"""
