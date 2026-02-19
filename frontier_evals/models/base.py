from __future__ import annotations

from frontier_evals.schema import ModelResponse


class BaseModel:
    def name(self) -> str:
        raise NotImplementedError

    def generate(
        self,
        prompt: str,
        *,
        temperature: float = 0.0,
        max_tokens: int = 256,
        stop: list[str] | None = None,
    ) -> ModelResponse:
        raise NotImplementedError
