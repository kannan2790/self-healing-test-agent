from dataclasses import dataclass
from typing import Protocol

from anthropic import Anthropic
from dotenv import load_dotenv


@dataclass
class LLMResponse:
    """What the agent sees, regardless of which client produced it."""
    content: list[dict]      # content blocks, e.g. {"type": "text", "text": "..."}
    stop_reason: str
    input_tokens: int
    output_tokens: int


class LLMClient(Protocol):
    def complete(self, system: str, messages: list[dict], tools: list[dict],
                 max_tokens: int = 2048) -> LLMResponse: ...


class ClaudeClient:
    def __init__(self, model: str, timeout: float = 60.0):
        load_dotenv()
        self.model = model
        # max_retries=0: retries are OUR job (Phase 5), so the behaviour is visible and testable.
        self._client = Anthropic(timeout=timeout, max_retries=0)

    def complete(self, system, messages, tools, max_tokens=2048) -> LLMResponse:
        kwargs = {"tools": tools} if tools else {}
        r = self._client.messages.create(
            model=self.model, system=system, messages=messages,
            max_tokens=max_tokens, **kwargs,
        )
        return LLMResponse(
            content=[block.model_dump() for block in r.content],
            stop_reason=r.stop_reason,
            input_tokens=r.usage.input_tokens,
            output_tokens=r.usage.output_tokens,
        )


class FakeClient:
    """Plays back a script. Each item is either an LLMResponse to return or an Exception to raise."""

    def __init__(self, script: list):
        self.script = list(script)
        self.calls: list[dict] = []

    def complete(self, system, messages, tools, max_tokens=2048) -> LLMResponse:
        self.calls.append({"system": system, "messages": messages, "tools": tools})
        if not self.script:
            raise RuntimeError("FakeClient script exhausted")
        item = self.script.pop(0)
        if isinstance(item, Exception):
            raise item
        return item


def text_response(text: str, stop_reason: str = "end_turn") -> LLMResponse:
    """Helper for tests: a plain text reply."""
    return LLMResponse([{"type": "text", "text": text}], stop_reason, 10, 5)