from __future__ import annotations

from frontier_evals.models.base import BaseModel
from frontier_evals.schema import ModelResponse


class HFLocalModel(BaseModel):
    def __init__(self, hf_model: str, device: str = "auto") -> None:
        try:
            from transformers import AutoModelForCausalLM, AutoTokenizer  # type: ignore
            import torch  # type: ignore
        except Exception as exc:
            raise RuntimeError("HFLocalModel requires: pip install transformers torch") from exc

        self.hf_model = hf_model
        self._name = f"hf:{hf_model}"
        self.tok = AutoTokenizer.from_pretrained(hf_model, use_fast=True)
        self.model = AutoModelForCausalLM.from_pretrained(hf_model)
        self._torch = torch

        self.device = (
            "cuda"
            if device == "auto" and torch.cuda.is_available()
            else ("cpu" if device == "auto" else device)
        )
        self.model.to(self.device)
        self.model.eval()

        if self.tok.pad_token_id is None and self.tok.eos_token_id is not None:
            self.tok.pad_token = self.tok.eos_token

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
        inputs = self.tok(prompt, return_tensors="pt")
        inputs = {k: v.to(self.device) for k, v in inputs.items()}
        gen_kwargs = {
            "max_new_tokens": int(max_tokens),
            "do_sample": temperature > 0.0,
            "temperature": float(max(1e-6, temperature)),
            "pad_token_id": self.tok.pad_token_id,
            "eos_token_id": self.tok.eos_token_id,
        }
        with self._torch.no_grad():
            output_ids = self.model.generate(**inputs, **gen_kwargs)
        text = self.tok.decode(output_ids[0], skip_special_tokens=True)
        if text.startswith(prompt):
            text = text[len(prompt) :]
        if stop:
            for marker in stop:
                idx = text.find(marker)
                if idx != -1:
                    text = text[:idx]
                    break
        return ModelResponse(text=text.strip(), raw={"provider": "hf", "model": self.hf_model})
