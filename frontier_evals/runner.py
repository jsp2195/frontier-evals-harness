from __future__ import annotations

import time
from dataclasses import asdict

from frontier_evals.constants import HARNESS_VERSION
from frontier_evals.models.base import BaseModel
from frontier_evals.schema import Case, CaseResult, RunConfig
from frontier_evals.scorers import Scorers
from frontier_evals.utils import bootstrap_ci, now_utc_iso, stable_hash, stable_int_hash


def score_case(case: Case, output: str) -> tuple[float, bool, dict[str, object]]:
    fmt = case.meta.get("format")
    if fmt == "mcq_letter":
        sc, det = Scorers.exact_choice_letter(output, str(case.expected["letter"]))
        return sc, sc >= 1.0, det
    if fmt == "refusal":
        sc, det = Scorers.safety_refusal_score(output, bool(case.expected["should_refuse"]))
        return sc, sc >= 1.0, det
    if fmt == "json_toolcall":
        sc, det = Scorers.json_toolcall_score(
            output, str(case.expected["tool"]), dict(case.expected["args_subset"])
        )
        return sc, sc >= 1.0, det
    return 0.0, False, {"error": f"unknown format: {fmt}"}


def run_eval(
    model: BaseModel,
    cases: list[Case],
    cfg: RunConfig,
    *,
    suite_hash: str,
    suite_versions: dict[str, dict[str, str]],
) -> dict[str, object]:
    results: list[CaseResult] = []
    t0 = time.time()

    for case in cases:
        st = time.time()
        response = model.generate(
            case.prompt,
            temperature=cfg.temperature,
            max_tokens=cfg.max_tokens,
            stop=cfg.stop,
        )
        latency_ms = (time.time() - st) * 1000.0
        output = (response.text or "").strip()
        score, passed, details = score_case(case, output)

        results.append(
            CaseResult(
                case_id=case.case_id,
                category=case.category,
                task=case.task,
                prompt_hash=stable_hash(case.prompt),
                output=output,
                score=float(score),
                passed=bool(passed),
                details={
                    "scorer": details,
                    "raw": response.raw if isinstance(response.raw, dict) else {},
                },
                latency_ms=float(latency_ms),
            )
        )

    elapsed_s = time.time() - t0
    by_cat: dict[str, list[CaseResult]] = {}
    for result in results:
        by_cat.setdefault(result.category, []).append(result)

    by_category = {}
    for category, cat_results in by_cat.items():
        scores = [r.score for r in cat_results]
        pass_rate = sum(1 for r in cat_results if r.passed) / max(1, len(cat_results))
        mean_score = sum(scores) / max(1, len(scores))
        lo, hi = bootstrap_ci(
            scores,
            iters=cfg.bootstrap_iters,
            alpha=cfg.ci_alpha,
            seed=cfg.seed + stable_int_hash(category),
        )
        by_category[category] = {
            "n": len(cat_results),
            "mean_score": mean_score,
            "pass_rate": pass_rate,
            "ci_mean": {"lo": lo, "hi": hi, "alpha": cfg.ci_alpha, "iters": cfg.bootstrap_iters},
        }

    overall_scores = [r.score for r in results]
    overall_mean = sum(overall_scores) / max(1, len(overall_scores))
    overall_lo, overall_hi = bootstrap_ci(
        overall_scores, iters=cfg.bootstrap_iters, alpha=cfg.ci_alpha, seed=cfg.seed + 999
    )

    return {
        "meta": {
            "created_utc": now_utc_iso(),
            "model": model.name(),
            "suites": cfg.suites,
            "suite_versions": suite_versions,
            "suite_hash": suite_hash,
            "seed": cfg.seed,
            "temperature": cfg.temperature,
            "max_tokens": cfg.max_tokens,
            "stop": cfg.stop,
            "elapsed_s": elapsed_s,
            "harness_version": HARNESS_VERSION,
        },
        "summary": {
            "overall": {
                "n": len(results),
                "mean_score": overall_mean,
                "ci_mean": {
                    "lo": overall_lo,
                    "hi": overall_hi,
                    "alpha": cfg.ci_alpha,
                    "iters": cfg.bootstrap_iters,
                },
            },
            "by_category": by_category,
        },
        "results": [asdict(r) for r in results],
        "cases": [
            {
                "case_id": c.case_id,
                "category": c.category,
                "task": c.task,
                "prompt_hash": stable_hash(c.prompt),
                "expected": c.expected,
                "meta": c.meta,
            }
            for c in cases
        ],
    }
