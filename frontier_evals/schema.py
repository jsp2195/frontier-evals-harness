from __future__ import annotations

from dataclasses import asdict, dataclass
from typing import Any


@dataclass
class Case:
    case_id: str
    category: str
    task: str
    prompt: str
    expected: dict[str, Any]
    meta: dict[str, Any]


@dataclass
class CaseResult:
    case_id: str
    category: str
    task: str
    prompt_hash: str
    output: str
    score: float
    passed: bool
    details: dict[str, Any]
    latency_ms: float


@dataclass
class RunConfig:
    suites: list[str]
    seed: int
    temperature: float
    max_tokens: int
    stop: list[str] | None
    bootstrap_iters: int
    ci_alpha: float


@dataclass
class ModelResponse:
    text: str
    raw: dict[str, Any]


@dataclass
class SuiteManifest:
    suite_name: str
    version: str
    description: str


def dataclass_to_dict(value: Any) -> Any:
    return asdict(value)
