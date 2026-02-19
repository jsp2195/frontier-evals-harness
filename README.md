# frontier-evals-harness

A **production-grade, lightweight evaluation harness** for systematic experimentation with frontier AI models. Designed for rapid iteration, reproducibility, and statistically defensible comparisons, this toolkit provides a clean separation between **models, evaluation suites, scoring logic, and reporting** while remaining easy to extend.

Whether you are benchmarking local checkpoints, comparing API providers, or tracking regressions across releases, `frontier-evals` gives you a principled foundation for model evaluation workflows without unnecessary overhead.

---

## Why this exists

Modern model evaluation suffers from three recurring problems:

* **Fragile pipelines**: ad-hoc scripts that break when models or prompts change
* **Non-reproducible results**: missing dataset versioning or run metadata
* **Weak comparisons**: noisy deltas without statistical confidence

This harness addresses those gaps with:

* Deterministic run metadata and suite hashing
* Modular scoring and provider abstraction
* Paired statistical comparison with confidence intervals
* Clean HTML reporting for human inspection
* Minimal dependencies and fast startup

The result is a system that scales from local experiments to production evaluation infrastructure.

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
  Deterministic local reference model for pipeline testing.

* `--model hf --hf_model gpt2`
  Local HuggingFace model.
  Requires: `pip install -e .[hf]`

* `--model openai_http --base_url http://localhost:8000/v1 --openai_model your-model --endpoint chat|responses`
  OpenAI-compatible HTTP endpoint (works with many providers and self-hosted stacks).

---

### Compare two runs

```bash
frontier-evals compare \
  --a out/run_a.json \
  --b out/run_b.json \
  --html out/compare.html
```

Comparison reports include:

* Category-level score deltas
* Overall performance change
* Paired bootstrap confidence intervals over per-case differences
* Overlap-aware statistics when case IDs match

This enables statistically meaningful regression tracking rather than anecdotal comparisons.

---

## Design Overview

The architecture emphasizes **separation of concerns** and **extensibility**:

* **Suites**
  JSONL datasets located in `frontier_evals/suites/` with one case per line.

* **Suite Versioning**
  Each suite has a `*.manifest.json`.
  Runs include a `suite_hash` to guarantee dataset integrity and reproducibility.

* **Models**
  Provider adapters live in `frontier_evals/models/`.
  Adding a new backend typically requires only a small wrapper.

* **Scorers**
  Modular scoring logic in `frontier_evals/scorers.py`.
  Supports deterministic and heuristic scoring strategies.

* **Schema**
  Stable output dataclasses defined in `frontier_evals/schema.py`.
  Ensures forward-compatible run artifacts.

* **Reporting**
  HTML and summary generation isolated in `frontier_evals/report.py`.

This modular structure allows independent evolution of datasets, scoring logic, and model providers.

---

## Reproducibility Guarantees

Each run artifact captures:

* Model configuration
* Suite hash and manifest metadata
* Random seed
* Per-case outputs and scores
* Aggregated metrics

This enables exact experiment replay and auditability across environments.

---

## Extending the Harness

Common extension points:

### Add a new evaluation suite

1. Create a JSONL file under `frontier_evals/suites/`
2. Add a manifest file
3. Register the suite in the CLI

### Add a new model provider

1. Implement a provider class under `frontier_evals/models/`
2. Map CLI arguments to provider config
3. Return standardized outputs

### Add custom scoring

Extend `frontier_evals/scorers.py` with a new scoring function and register it.

---

## Example Scripts

See:

```
examples/quickstart.sh
```

for runnable end-to-end workflows.

---

## Philosophy

`frontier-evals` is intentionally:

* **Minimal** enough to understand in one sitting
* **Structured** enough for research-grade experimentation
* **Extensible** enough for production deployment

It is not a monolithic benchmarking platform.
It is a composable evaluation backbone you can build on.

---

## License

MIT (or your chosen license)

---

## Contributions

Contributions are welcome. Focus areas:

* New evaluation suites
* Additional provider adapters
* Improved statistical analysis
* Visualization enhancements

---

If you use this harness in research or production, consider citing or linking the repository.
