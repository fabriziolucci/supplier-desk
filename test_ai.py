import requests
import drafting
from triage import EXAMPLES, GUIDE
from streamlit.testing.v1 import AppTest


def test_live_path_with_fake_transport(monkeypatch):
    monkeypatch.setenv("OPENAI_API_KEY", "demo")
    def fake(url, **kwargs):
        assert kwargs["json"]["store"] is False
        assert kwargs["json"]["messages"][-1]["content"] == EXAMPLES["Save progress"]
        response = requests.Response()
        response.status_code = 200
        response._content = b'{"choices":[{"finish_reason":"stop","message":{"content":"{\\"category\\":\\"Resume work\\",\\"draft\\":\\"You can return tomorrow. Your progress is saved.\\"}"}}]}'
        return response
    monkeypatch.setattr(requests, "post", fake)
    app = AppTest.from_file("app.py", default_timeout=20).run()
    app.selectbox[0].select("Save progress").run()
    app.checkbox[0].check().run()
    app.button[0].click().run()
    app.button[1].click().run()
    row = app.session_state["history"][0]
    assert row["mode"].startswith("AI draft") and row["source"] == GUIDE


def test_guard(monkeypatch):
    monkeypatch.setenv("OPENAI_API_KEY", "demo")
    monkeypatch.setattr(drafting, "generate", lambda *args: {"category":"Absent layer", "draft":"Select Not applicable if available."})
    assert drafting.analyse("It's stuck at 75%", True)["route"] == "Clarify"
    assert drafting.analyse("I have a question", True)["route"] == "Escalate"


def test_offline(monkeypatch):
    monkeypatch.delenv("OPENAI_API_KEY", raising=False)
    assert "Missing" in drafting.analyse("Can I finish later?", True)["mode"]
    monkeypatch.setenv("OPENAI_API_KEY", "demo")
    def timeout(*args):
        raise requests.Timeout()
    monkeypatch.setattr(drafting, "generate", timeout)
    assert "unavailable" in drafting.analyse("Can I finish later?", True)["mode"]
    assert "No API call" in drafting.analyse(EXAMPLES["Suspicious request"], True)["mode"]


FRUSTRATED = ("Hi team, I'm getting a bit frustrated. I've spent nearly an hour filling out "
              "the packaging information for our products and the progress bar is still showing "
              "75%. I have no idea what I'm missing. Can someone please help me?")


def test_cold_reply_repaired(monkeypatch):
    monkeypatch.setenv("OPENAI_API_KEY", "demo")
    monkeypatch.setattr(drafting, "generate", lambda *args: {
        "category": "Incomplete record", "draft": drafting.KNOWLEDGE["Incomplete record"][2]})
    row = drafting.analyse(FRUSTRATED, True)
    assert "Local personalised" in row["mode"]
    assert all(x in row["draft"] for x in ["nearly an hour", "75%", "SKU", "step", "frustrating"])
    assert "not applicable" not in row["draft"]
    assert row["route"] == "Clarify"


def test_keep_natural_answer():
    reply = "Seeing 75% after almost an hour sounds frustrating. Which step is pending for this SKU?"
    assert drafting.check_tone(FRUSTRATED, reply) == (reply, False)


def test_neutral_and_negated():
    for ticket in ("Stuck at 75%", "I'm not frustrated, just asking about 75%"):
        assert drafting.check_tone(ticket, "Original") == ("Original", False)


def test_no_template_in_prompt():
    for evidence, _, reply in drafting.KNOWLEDGE.values():
        assert evidence in drafting.POLICY and reply not in drafting.POLICY


def test_known_product():
    reply, changed = drafting.check_tone(FRUSTRATED + " SKU: ABC-123", "Cold draft")
    assert changed and "product code" not in reply


def test_first_case_ui(monkeypatch):
    monkeypatch.setenv("OPENAI_API_KEY", "demo")
    def generic(ticket, key):
        assert ticket == FRUSTRATED
        return {"category": "Incomplete record", "draft": drafting.KNOWLEDGE["Incomplete record"][2]}
    monkeypatch.setattr(drafting, "generate", generic)
    app = AppTest.from_file("app.py", default_timeout=20).run()
    app.checkbox[0].check().run()
    app.button[0].click().run()
    assert "nearly an hour" in app.text_area[1].value
    app.button[1].click().run()
    assert "Local personalised" in app.session_state["history"][0]["mode"]
