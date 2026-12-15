import os
import tempfile

# Configure before the app is imported: no AI key, temp DB, known admin token.
os.environ.pop("ANTHROPIC_API_KEY", None)
os.environ.pop("ANTHROPIC_AUTH_TOKEN", None)
os.environ["DATABASE_PATH"] = os.path.join(tempfile.mkdtemp(), "test.db")
os.environ["ADMIN_TOKEN"] = "secret-token"

from fastapi.testclient import TestClient  # noqa: E402

from app.main import app, _hits  # noqa: E402
from app.models import LeadIn  # noqa: E402
from app.qualifier import qualify_with_rules  # noqa: E402

client = TestClient(app)

HOT_LEAD = {
    "name": "Maria Lopez",
    "email": "maria@northwind-logistics.com",
    "company": "Northwind Logistics",
    "budget": "$10,000+",
    "timeline": "ASAP",
    "message": "We need to automate our order intake: emails come in, someone retypes them "
    "into our CRM. Can you build an AI workflow for this? We'd like a quote this week.",
}


def setup_function():
    _hits.clear()


def test_hot_lead_scores_high():
    q = qualify_with_rules(LeadIn(**HOT_LEAD))
    assert q.tier == "hot" and q.score >= 75


def test_spam_is_detected():
    q = qualify_with_rules(LeadIn(name="Bob", email="bob@gmail.com",
                                  message="We offer cheap SEO services and backlinks for your site"))
    assert q.tier == "spam"


def test_vague_lead_is_cold():
    q = qualify_with_rules(LeadIn(name="Sam", email="sam@gmail.com", message="hi, just curious what you do"))
    assert q.tier == "cold"


def test_submit_and_dashboard():
    r = client.post("/api/leads", json=HOT_LEAD)
    assert r.status_code == 200 and r.json()["ok"] is True

    assert client.get("/dashboard").status_code == 401
    page = client.get("/dashboard?token=secret-token")
    assert page.status_code == 200 and "Maria Lopez" in page.text

    leads = client.get("/api/leads", headers={"X-Admin-Token": "secret-token"}).json()
    assert leads[0]["tier"] == "hot"
    csv_text = client.get("/api/leads.csv?token=secret-token").text
    assert "Northwind Logistics" in csv_text


def test_html_is_escaped_in_dashboard():
    client.post("/api/leads", json={"name": "<script>alert(1)</script>", "email": "x@acme.io",
                                    "message": "Please build an automation project for our CRM"})
    page = client.get("/dashboard?token=secret-token").text
    assert "<script>alert(1)</script>" not in page


def test_form_post_and_validation():
    r = client.post("/api/leads", data={"name": "Ann", "email": "ann@acme.io",
                                        "message": "Need a chatbot built"})
    assert r.status_code == 200
    bad = client.post("/api/leads", json={"name": "No email", "message": "hello"})
    assert bad.status_code == 422


def test_honeypot_and_rate_limit():
    before = len(client.get("/api/leads?token=secret-token").json())
    client.post("/api/leads", json={**HOT_LEAD, "hp": "i am a bot"})
    assert len(client.get("/api/leads?token=secret-token").json()) == before

    codes = [client.post("/api/leads", json=HOT_LEAD).status_code for _ in range(7)]
    assert 429 in codes
