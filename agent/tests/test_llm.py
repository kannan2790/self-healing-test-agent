import os

import pytest

from agent.config import CHEAP_MODEL
from agent.llm import ClaudeClient, FakeClient, text_response


def test_fake_returns_script_in_order_and_records_calls():
    fake = FakeClient([text_response("one"), text_response("two")])
    assert fake.complete("sys", [{"role": "user", "content": "a"}], []).content[0]["text"] == "one"
    assert fake.complete("sys", [{"role": "user", "content": "b"}], []).content[0]["text"] == "two"
    assert len(fake.calls) == 2


def test_fake_raises_scripted_error():
    fake = FakeClient([TimeoutError("simulated timeout")])
    with pytest.raises(TimeoutError):
        fake.complete("sys", [], [])


@pytest.mark.skipif(os.getenv("RUN_REAL_API") != "1", reason="costs money; set RUN_REAL_API=1")
def test_real_claude_call():
    client = ClaudeClient(CHEAP_MODEL)
    r = client.complete("Answer in one word.", [{"role": "user", "content": "Say pong"}], [], max_tokens=10)
    assert "pong" in r.content[0]["text"].lower()
    assert r.input_tokens > 0 and r.output_tokens > 0