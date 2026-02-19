# Contributing

## Setup

```bash
pip install -e .
pip install pytest ruff
```

## Add a new suite

1. Add `<name>.manifest.json` and `<name>.jsonl` in `frontier_evals/suites/`.
2. Ensure every case has fields: `case_id`, `category`, `task`, `prompt`, `expected`, `meta`.
3. Add suite name via `--suites <name>` in local runs.

## Add a new scorer

1. Implement scorer function in `frontier_evals/scorers.py`.
2. Reference it in `runner.score_case` using `case.meta["format"]`.
3. Add unit tests under `tests/test_scorers.py`.

## Add a new model provider

1. Create module in `frontier_evals/models/` implementing `BaseModel`.
2. Wire into `build_model()` in `frontier_evals/cli.py`.
3. Add tests for deterministic behavior where practical.
