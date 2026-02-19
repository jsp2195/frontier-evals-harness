from frontier_evals.models.dummy import DummyModel
from frontier_evals.report import render_report_html
from frontier_evals.runner import run_eval
from frontier_evals.schema import RunConfig
from frontier_evals.suite_loader import load_suites


def test_report_html_smoke():
    suites = ["capability"]
    cases, manifests, suite_hash = load_suites(suites, seed=0)
    cfg = RunConfig(
        suites=suites,
        seed=0,
        temperature=0.0,
        max_tokens=64,
        stop=None,
        bootstrap_iters=50,
        ci_alpha=0.05,
    )
    run = run_eval(DummyModel(), cases, cfg, suite_hash=suite_hash, suite_versions=manifests)
    html = render_report_html(run)
    assert "Frontier Evals Report" in html
    assert "Case results" in html
    assert "suite_hash" not in html.lower() or "Suite hash" in html
