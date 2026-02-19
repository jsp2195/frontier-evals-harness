from __future__ import annotations

import json
import time
import urllib.request

from frontier_evals.models.base import BaseModel
from frontier_evals.schema import ModelResponse


class OpenAIHTTPModel(BaseModel):
    def __init__(
        self,
        base_url: str,
        api_key: str,
        model: str,
        timeout_s: float = 60.0,
        endpoint: str = "chat",
        max_retries: int = 3,
    ) -> None:
        self.base_url = base_url.rstrip("/")
        self.api_key = api_key
        self.model_id = model
        self.timeout_s = timeout_s
        self.endpoint = endpoint
        self.max_retries = max_retries

    def name(self) -> str:
        return f"openai_http:{self.model_id}"

    def generate(
        self,
        prompt: str,
        *,
        temperature: float = 0.0,
        max_tokens: int = 256,
        stop: list[str] | None = None,
    ) -> ModelResponse:
        if self.endpoint == "responses":
            url = f"{self.base_url}/responses"
            payload: dict[str, object] = {
                "model": self.model_id,
                "input": prompt,
                "temperature": float(temperature),
                "max_output_tokens": int(max_tokens),
            }
        else:
            url = f"{self.base_url}/chat/completions"
            payload = {
                "model": self.model_id,
                "messages": [{"role": "user", "content": prompt}],
                "temperature": float(temperature),
                "max_tokens": int(max_tokens),
            }
        if stop:
            payload["stop"] = stop

        data = json.dumps(payload).encode("utf-8")
        last_err = None
        for attempt in range(1, self.max_retries + 1):
            req = urllib.request.Request(url, data=data, method="POST")
            req.add_header("Content-Type", "application/json")
            if self.api_key:
                req.add_header("Authorization", f"Bearer {self.api_key}")
            try:
                with urllib.request.urlopen(req, timeout=self.timeout_s) as resp:
                    raw = json.loads(resp.read().decode("utf-8", errors="replace"))
                text = self._extract_text(raw)
                return ModelResponse(text=self._apply_stop(text, stop), raw=raw)
            except Exception as exc:  # network/HTTP errors
                last_err = str(exc)
                if attempt < self.max_retries:
                    time.sleep(0.25 * (2 ** (attempt - 1)))

        return ModelResponse(
            text="", raw={"error": last_err or "unknown", "provider": "openai_http"}
        )

    def _apply_stop(self, text: str, stop: list[str] | None) -> str:
        if stop:
            for marker in stop:
                idx = text.find(marker)
                if idx != -1:
                    return text[:idx]
        return text

    def _extract_text(self, raw: dict[str, object]) -> str:
        if self.endpoint == "responses":
            output = raw.get("output", [])
            if isinstance(output, list):
                chunks: list[str] = []
                for item in output:
                    if isinstance(item, dict):
                        content = item.get("content", [])
                        if isinstance(content, list):
                            for block in content:
                                if isinstance(block, dict) and isinstance(block.get("text"), str):
                                    chunks.append(block["text"])
                if chunks:
                    return "".join(chunks)
            text = raw.get("output_text")
            return text if isinstance(text, str) else ""
        try:
            choices = raw["choices"]
            return choices[0]["message"]["content"]
        except Exception:
            return ""
