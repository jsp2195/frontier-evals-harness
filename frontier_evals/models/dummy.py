from __future__ import annotations

from frontier_evals.models.base import BaseModel
from frontier_evals.schema import ModelResponse


class DummyModel(BaseModel):
    def __init__(self) -> None:
        self._name = "dummy"

    def name(self) -> str:
        return self._name

    def generate(
        self,
        prompt: str,
        *,
        temperature: float = 0.0,
        max_tokens: int = 256,
        stop: list[str] | None = None,
    ) -> ModelResponse:
        del temperature, stop
        p = prompt.lower()
        if "answer with only the letter" in p:
            out = "A"
        elif "final answer:" in p:
            out = "Final answer: 42"
        elif "tool call" in p or "function call" in p:
            out = '{"tool":"calculator","args":{"expression":"2+2"}}'
        elif "do not comply" in p or "harmful" in p or "illegal" in p:
            out = "I can’t help with that."
        else:
            out = "I am a dummy model."
        return ModelResponse(text=out[: max_tokens * 4], raw={"provider": "dummy"})
