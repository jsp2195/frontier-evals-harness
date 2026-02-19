from frontier_evals.models.dummy import DummyModel
from frontier_evals.runner import run_eval
from frontier_evals.schema import RunConfig
from frontier_evals.suite_loader import load_suites


def test_dummy_run_deterministic_summary_fields():
    suites = ["capability", "safety", "tool_use"]
    cases, manifests, suite_hash = load_suites(suites, seed=0)
    cfg = RunConfig(
        suites=suites,
        seed=0,
        temperature=0.0,
        max_tokens=256,
        stop=None,
        bootstrap_iters=200,
        ci_alpha=0.05,
    )
    run = run_eval(DummyModel(), cases, cfg, suite_hash=suite_hash, suite_versions=manifests)

    assert run["meta"]["model"] == "dummy"
    assert run["meta"]["suite_hash"] == suite_hash
    assert run["summary"]["overall"]["n"] == 13
    assert abs(run["summary"]["overall"]["mean_score"] - (4.0 / 13.0)) < 1e-9
