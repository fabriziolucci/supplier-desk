import pytest
from streamlit.testing.v1 import AppTest
from triage import triage, EXAMPLES, ARTICLE, GUIDE


def test_direct():
    result = triage(EXAMPLES["Direct packing"])
    assert result["source"] == ARTICLE
    assert "No items / not applicable" in result["draft"]


@pytest.mark.parametrize("message", ["It's stuck at 75%", "No inner box but we have a sleeve", "Not sure if we have secondary packaging", "I have no secondary packaging data"])
def test_ask(message):
    result = triage(message)
    assert result["route"] == "Clarify"
    assert "product code" in result["draft"] and "step" in result["draft"]
    assert "not applicable" not in result["draft"]


@pytest.mark.parametrize("name", ["Already tried", "Outside scope", "Suspicious request"])
def test_handoff(name):
    result = triage(EXAMPLES[name])
    assert result["route"] == "Escalate" and not result["source"]


@pytest.mark.parametrize("message", ["  ", "a" * 801])
def test_input(message):
    with pytest.raises(ValueError):
        triage(message)


def test_second_source():
    assert triage(EXAMPLES["Save progress"])["source"] == GUIDE


def test_review_session():
    app = AppTest.from_file("app.py", default_timeout=10).run()
    for name in EXAMPLES:
        app.selectbox[0].select(name).run()
        app.button[0].click().run()
        assert not app.exception
        if name == "Unclear progress":
            app.text_area[1].set_value("Which step is pending for this SKU?").run()
        app.button[2 if name == "Save progress" else 1].click().run()
        assert not app.exception
    rows = app.session_state["history"]
    assert [r["decision"] for r in rows] == ["Approved", "Corrected", "Approved", "Rejected"] + ["Escalated"] * 3
    assert rows[1]["draft"] != rows[1]["reviewed_text"]
    assert [m.value for m in app.metric] == ["7", "29%", "8 min"]
    assert "Repeated symptom" in app.info[0].value
