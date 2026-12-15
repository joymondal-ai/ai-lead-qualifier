"""Push qualified leads to any webhook: Slack, Zapier, Make, n8n, HubSpot workflows..."""

import json
import logging
import urllib.request

from .config import settings
from .models import LeadOut
from .storage import lead_to_flat_dict

log = logging.getLogger(__name__)

TIER_EMOJI = {"hot": ":fire:", "warm": ":sunny:", "cold": ":snowflake:", "spam": ":no_entry:"}


def build_payload(item: LeadOut) -> dict:
    q = item.qualification
    summary = (
        f"{TIER_EMOJI.get(q.tier, '')} New {q.tier.upper()} lead ({q.score}/100): "
        f"{item.lead.name} <{item.lead.email}>"
        + (f" from {item.lead.company}" if item.lead.company else "")
        + f"\nIntent: {q.intent}\nNext step: {q.next_action}"
    )
    # "text" makes Slack/Discord-style incoming webhooks render it directly;
    # "lead" carries every field for Zapier / Make / n8n / CRM mapping.
    return {"text": summary, "lead": lead_to_flat_dict(item)}


def notify(item: LeadOut) -> bool:
    if not settings.webhook_url or item.qualification.score < settings.notify_min_score:
        return False
    body = json.dumps(build_payload(item)).encode("utf-8")
    request = urllib.request.Request(
        settings.webhook_url, data=body, headers={"Content-Type": "application/json"}
    )
    try:
        with urllib.request.urlopen(request, timeout=10) as response:
            return 200 <= response.status < 300
    except Exception:
        log.exception("Webhook delivery failed")
        return False
