from __future__ import annotations


def score_contains_keyword(output: str, keyword: str) -> tuple[float, dict[str, object]]:
    ok = keyword.lower() in output.lower()
    return (1.0 if ok else 0.0, {"keyword": keyword, "found": ok})
