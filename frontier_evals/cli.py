from __future__ import annotations

import argparse

from frontier_evals.constants import DEFAULT_BOOTSTRAP_ITERS, DEFAULT_CI_ALPHA, DEFAULT_SUITES
from frontier_evals.models import BaseModel, DummyModel, HFLocalModel, OpenAIHTTPModel
from frontier_evals.report import render_compare_html, render_report_html
from frontier_evals.runner import run_eval
from frontier_evals.schema import RunConfig
from frontier_evals.suite_loader import load_suites
from frontier_evals.utils import mkdirp, safe_json_dump, safe_read_json


def build_model(args: argparse.Namespace) -> BaseModel:
    if args.model == "dummy":
        return DummyModel()
    if args.model == "openai_http":
        if not args.base_url:
            raise ValueError("--base_url is required for openai_http")
        return OpenAIHTTPModel(
            base_url=args.base_url,
            api_key=args.api_key or "",
            model=args.openai_model or "unknown",
            endpoint=args.endpoint,
        )
    if args.model == "hf":
        if not args.hf_model:
            raise ValueError("--hf_model is required for hf")
        return HFLocalModel(hf_model=args.hf_model, device=args.device)
    raise ValueError(f"Unknown model type: {args.model}")


def cmd_run(args: argparse.Namespace) -> None:
    model = build_model(args)
    suites = (
        [s.strip() for s in args.suites.split(",") if s.strip()] if args.suites else DEFAULT_SUITES
    )
    cases, suite_versions, suite_hash = load_suites(suites, seed=args.seed)
    cfg = RunConfig(
        suites=suites,
        seed=args.seed,
        temperature=args.temperature,
        max_tokens=args.max_tokens,
        stop=args.stop.split(",") if args.stop else None,
        bootstrap_iters=args.bootstrap_iters,
        ci_alpha=args.ci_alpha,
    )
    run = run_eval(model, cases, cfg, suite_hash=suite_hash, suite_versions=suite_versions)
    safe_json_dump(run, args.out)
    print(f"Wrote JSON: {args.out}")

    if args.html:
        html = render_report_html(run)
        mkdirp(args.html)
        with open(args.html, "w", encoding="utf-8") as handle:
            handle.write(html)
        print(f"Wrote HTML: {args.html}")


def cmd_compare(args: argparse.Namespace) -> None:
    a = safe_read_json(args.a)
    b = safe_read_json(args.b)
    html = render_compare_html(a, b)
    mkdirp(args.html)
    with open(args.html, "w", encoding="utf-8") as handle:
        handle.write(html)
    print(f"Wrote compare HTML: {args.html}")


def make_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="Frontier Evals Harness")
    sub = parser.add_subparsers(dest="cmd", required=True)

    run = sub.add_parser("run", help="Run eval suites and output JSON/HTML report")
    run.add_argument("--model", choices=["dummy", "hf", "openai_http"], default="dummy")
    run.add_argument(
        "--suites", default=",".join(DEFAULT_SUITES), help="Comma-separated suite list"
    )
    run.add_argument("--seed", type=int, default=0)
    run.add_argument("--temperature", type=float, default=0.0)
    run.add_argument("--max_tokens", type=int, default=256)
    run.add_argument("--stop", type=str, default=None, help="Comma-separated stop strings")
    run.add_argument("--bootstrap_iters", type=int, default=DEFAULT_BOOTSTRAP_ITERS)
    run.add_argument("--ci_alpha", type=float, default=DEFAULT_CI_ALPHA)
    run.add_argument("--base_url", type=str, default=None)
    run.add_argument("--api_key", type=str, default=None)
    run.add_argument("--openai_model", type=str, default=None)
    run.add_argument("--endpoint", choices=["chat", "responses"], default="chat")
    run.add_argument("--hf_model", type=str, default=None)
    run.add_argument("--device", type=str, default="auto")
    run.add_argument("--out", type=str, required=True)
    run.add_argument("--html", type=str, default=None)

    compare = sub.add_parser(
        "compare", help="Compare two run JSON files and output HTML delta report"
    )
    compare.add_argument("--a", type=str, required=True)
    compare.add_argument("--b", type=str, required=True)
    compare.add_argument("--html", type=str, required=True)

    return parser


def main() -> None:
    args = make_parser().parse_args()
    if args.cmd == "run":
        cmd_run(args)
    elif args.cmd == "compare":
        cmd_compare(args)
    else:
        raise RuntimeError("unreachable")


if __name__ == "__main__":
    main()
