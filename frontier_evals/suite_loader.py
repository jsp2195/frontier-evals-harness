from __future__ import annotations

import json
import random
from importlib import resources

from frontier_evals.schema import Case, SuiteManifest
from frontier_evals.utils import stable_hash


def load_suite_manifest(suite_name: str) -> SuiteManifest:
    text = (
        resources.files("frontier_evals.suites")
        .joinpath(f"{suite_name}.manifest.json")
        .read_text(encoding="utf-8")
    )
    data = json.loads(text)
    return SuiteManifest(**data)


def load_suite_cases(suite_name: str) -> list[Case]:
    suite_file = resources.files("frontier_evals.suites").joinpath(f"{suite_name}.jsonl")
    cases: list[Case] = []
    for line in suite_file.read_text(encoding="utf-8").splitlines():
        if not line.strip():
            continue
        data = json.loads(line)
        cases.append(Case(**data))
    return cases


def load_suites(
    suites: list[str], seed: int = 0
) -> tuple[list[Case], dict[str, dict[str, str]], str]:
    all_cases: list[Case] = []
    manifests: dict[str, dict[str, str]] = {}
    hash_buffer: list[str] = []
    for suite_name in suites:
        manifest = load_suite_manifest(suite_name)
        manifests[suite_name] = {
            "suite_name": manifest.suite_name,
            "version": manifest.version,
            "description": manifest.description,
        }
        suite_path = resources.files("frontier_evals.suites").joinpath(f"{suite_name}.jsonl")
        suite_raw = suite_path.read_text(encoding="utf-8")
        hash_buffer.append(manifest.version)
        hash_buffer.append(suite_raw)
        suite_cases = load_suite_cases(suite_name)
        random.Random(seed).shuffle(suite_cases)
        all_cases.extend(suite_cases)
    return all_cases, manifests, stable_hash("\n".join(hash_buffer))
