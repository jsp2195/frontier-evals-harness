# frontier-evals-harness

A lightweight but production-oriented evaluation harness for experimenting with frontier models.

This repo grew out of a practical need: running consistent capability and safety evaluations across rapidly changing model variants without rewriting pipelines every week. The focus is on **reproducibility, statistical rigor, and iteration speed**, with minimal infrastructure overhead.

If you are benchmarking checkpoints, comparing providers, or tracking regressions across releases, this is meant to be a clean foundation you can actually live with long term.

---

## Why this exists

In practice, model evaluation workflows tend to degrade over time:

* Scripts fork and drift across experiments
* Dataset versions become ambiguous
* Results are compared informally without statistical grounding

This harness tries to solve those problems without becoming a heavyweight platform.

Key properties:

* Deterministic run metadata with suite hashing
* Modular provider and scoring abstractions
* Paired statistical comparisons with confidence intervals
* Human-readable HTML reports
* Small dependency surface and fast startup

The goal is not to replace large benchmark ecosystems. It is to provide a reliable evaluation spine that scales from local experiments to research infrastructure.

---

## Quickstart

```bash
pip install -e .
python -m frontier_evals run --model dummy --out out/run.json --html out/report.html
frontier-evals compare --a out/run.json --b out/run.json --html out/compare.html
```

---

## CLI Usage

### Run an evaluation

```bash
frontier-evals run \
  --model dummy \
  --suites capability,safety,tool_use \
  --seed 0 \
  --out out/run.json \
  --html out/report.html
```

Model backends:

* `--model dummy`
  Deterministic local reference model for pipeline validation.

* `--model hf --hf_model gpt2`
  Local HuggingFace model.
  Requires: `pip install -e .[hf]`

* `--model openai_http --base_url http://localhost:8000/v1 --openai_model your-model --endpoint chat|responses`
  OpenAI-compatible HTTP endpoint. Works with many hosted and self-served stacks.

---

### Compare two runs

```bash
frontier-evals compare \
  --a out/run_a.json \
  --b out/run_b.json \
  --html out/compare.html
```

The comparison pipeline reports:

* Category-level deltas
* Overall score differences
* Paired bootstrap confidence intervals over per-case changes
* Overlap-aware statistics when case IDs match

This makes regression detection materially more reliable than simple averages.

---

## Design Overview

The architecture separates evaluation concerns so components can evolve independently:

```
Suites → Model Provider → Scorer → Run Artifact → Report
```

Core components:

* **Suites**
  JSONL datasets under `frontier_evals/suites/`, one case per line.

* **Suite Versioning**
  Each suite has a manifest (`*.manifest.json`).
  Runs embed a `suite_hash` to guarantee dataset integrity.

* **Models**
  Provider adapters live in `frontier_evals/models/`.
  Adding a backend is usually a thin wrapper.

* **Scorers**
  Modular scoring logic in `frontier_evals/scorers.py`.

* **Schema**
  Stable dataclasses in `frontier_evals/schema.py` define run artifacts.

* **Reporting**
  HTML and summaries generated in `frontier_evals/report.py`.

This structure is intentionally simple. You should be able to read the entire codebase quickly.

---

## Reproducibility

Each run artifact captures:

* Model configuration
* Suite manifest hash
* Random seed
* Per-case outputs and scores
* Aggregated metrics

This allows exact experiment replay and auditability across environments.

---

## Extending the Harness

Typical extension paths are straightforward.

### Add a new evaluation suite

1. Create a JSONL file in `frontier_evals/suites/`
2. Add a manifest file
3. Register the suite in the CLI

### Add a new model provider

1. Implement a provider in `frontier_evals/models/`
2. Map CLI arguments to configuration
3. Return standardized outputs

### Add custom scoring

Extend `frontier_evals/scorers.py` and register the scorer.

---

## Example Scripts

See:

```
examples/quickstart.sh
```

for runnable end-to-end commands.

---

## Scope and Philosophy

This project is intentionally opinionated:

* Small enough to understand in one sitting
* Structured enough for research or production use
* Flexible enough to plug into larger evaluation stacks

It is not meant to be a full benchmark platform or leaderboard system. It is a composable core you can build around.

---

## Limitations

* Assumes case independence for statistical comparisons
* Reporting is optimized for inspection, not dashboards
* No built-in orchestration layer for distributed runs

These can be layered on externally if needed.

---

## License

MIT

---

## Contributions

Contributions are welcome, especially:

* New evaluation suites
* Additional provider adapters
* Statistical analysis improvements
* Reporting and visualization upgrades

If you find this useful in research or production workflows, feel free to reference the repository.
