# frontier-evals-harness

A production-quality, lightweight evaluation harness for frontier model experimentation.

## Quickstart

```bash
pip install -e .
python -m frontier_evals run --model dummy --out out/run.json --html out/report.html
frontier-evals compare --a out/run.json --b out/run.json --html out/compare.html
```

## CLI usage

### Run

```bash
frontier-evals run \
  --model dummy \
  --suites capability,safety,tool_use \
  --seed 0 \
  --out out/run.json \
  --html out/report.html
```

Model options:
- `--model dummy` deterministic local model.
- `--model hf --hf_model gpt2` local HuggingFace model (`pip install -e .[hf]`).
- `--model openai_http --base_url http://localhost:8000/v1 --openai_model your-model --endpoint chat|responses`.

### Compare

```bash
frontier-evals compare --a out/run_a.json --b out/run_b.json --html out/compare.html
```

`compare` reports category deltas, overall delta, and paired-bootstrap CI over per-case score differences when case IDs overlap.

## Design overview

- **Suites** are JSONL files under `frontier_evals/suites/` with one case per line.
- **Suite versioning** is tracked via `*.manifest.json` and run output includes `suite_hash`.
- **Scorers** are modular in `frontier_evals/scorers.py`.
- **Models** are provider modules under `frontier_evals/models/`.
- **Reporting** is isolated in `frontier_evals/report.py`.
- **Stable output schema** is defined with dataclasses in `frontier_evals/schema.py`.

## Examples

See `examples/quickstart.sh` for runnable commands.
