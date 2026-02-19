from __future__ import annotations

import math

from frontier_evals.utils import bootstrap_ci, html_escape


def render_report_html(run: dict[str, object], title: str = "Frontier Evals Report") -> str:
    meta = run.get("meta", {})
    summary = run.get("summary", {})
    results = run.get("results", [])

    rows_html = []
    for r in results:
        rows_html.append(
            "<tr>"
            f"<td>{html_escape(str(r.get('category', '')))}</td>"
            f"<td>{html_escape(str(r.get('task', '')))}</td>"
            f"<td>{html_escape(str(r.get('case_id', '')))}</td>"
            f"<td>{float(r.get('score', 0.0)):.3f}</td>"
            f"<td>{'✅' if r.get('passed') else '❌'}</td>"
            f"<td>{html_escape(str(r.get('output', ''))[:200])}</td>"
            f"<td>{float(r.get('latency_ms', 0.0)):.1f}</td>"
            "</tr>"
        )

    cat_cards = []
    by_category = summary.get("by_category", {}) if isinstance(summary, dict) else {}
    for category, stat in by_category.items():
        ci = stat.get("ci_mean", {})
        cat_cards.append(
            "<div class='card'>"
            f"<div class='h'>{html_escape(category)}</div>"
            f"<div>n={int(stat.get('n', 0))} | mean={float(stat.get('mean_score', 0.0)):.3f}"
            f" | pass={100.0 * float(stat.get('pass_rate', 0.0)):.1f}%</div>"
            f"<div class='sub'>CI(mean): [{float(ci.get('lo', 0.0)):.3f}, {float(ci.get('hi', 0.0)):.3f}]</div>"
            "</div>"
        )

    overall = summary.get("overall", {}) if isinstance(summary, dict) else {}
    overall_ci = overall.get("ci_mean", {}) if isinstance(overall, dict) else {}
    overall_line = (
        f"Overall mean={float(overall.get('mean_score', 0.0)):.3f} "
        f"CI=[{float(overall_ci.get('lo', 0.0)):.3f}, {float(overall_ci.get('hi', 0.0)):.3f}] "
        f"n={int(overall.get('n', 0))}"
    )

    return f"""<!doctype html>
<html><head><meta charset='utf-8'/><title>{html_escape(title)}</title>
<style>
body {{ font-family: -apple-system, BlinkMacSystemFont, Segoe UI, Roboto, Arial, sans-serif; margin: 24px; }}
.grid {{ display: grid; grid-template-columns: repeat(3, minmax(220px, 1fr)); gap: 10px; margin: 12px 0 18px 0; }}
.card {{ border: 1px solid #ddd; border-radius: 10px; padding: 10px; }}
.card .h {{ font-weight: 600; margin-bottom: 6px; }}
table {{ width: 100%; border-collapse: collapse; }}
th, td {{ border-bottom: 1px solid #eee; padding: 8px; text-align: left; font-size: 13px; }}
th {{ cursor: pointer; user-select: none; background: #fafafa; position: sticky; top: 0; }}
.small {{ color: #666; font-size: 12px; }}
</style></head><body>
<h1>{html_escape(title)}</h1>
<div><b>Model:</b> {html_escape(str(meta.get("model", "")))}</div>
<div><b>When:</b> {html_escape(str(meta.get("created_utc", "")))} | <b>Suites:</b> {html_escape(", ".join(meta.get("suites", [])))}</div>
<div><b>Suite hash:</b> {html_escape(str(meta.get("suite_hash", "")))}</div>
<div><b>Summary:</b> {html_escape(overall_line)}</div>
<div class='grid'>{"".join(cat_cards)}</div>
<h2>Case results</h2><div class='small'>Tip: click column headers to sort.</div>
<table id='t'><thead><tr><th>category</th><th>task</th><th>case_id</th><th>score</th><th>pass</th><th>output</th><th>latency_ms</th></tr></thead>
<tbody>{"".join(rows_html)}</tbody></table>
<script>
(function() {{
const table=document.getElementById('t'); const body=table.tBodies[0]; let asc=true;
const get=(tr,i)=>tr.children[i].innerText;
table.tHead.addEventListener('click',(e)=>{{ const th=e.target.closest('th'); if(!th) return;
const idx=Array.from(th.parentNode.children).indexOf(th); const rows=Array.from(body.rows);
rows.sort((a,b)=>{{ const A=get(a,idx),B=get(b,idx); const nA=parseFloat(A),nB=parseFloat(B);
if(!isNaN(nA)&&!isNaN(nB)) return asc?(nA-nB):(nB-nA); return asc?A.localeCompare(B):B.localeCompare(A); }});
asc=!asc; rows.forEach(r=>body.appendChild(r)); }});
}})();
</script></body></html>"""


def _paired_bootstrap_ci(
    diffs: list[float], seed: int, iters: int = 2000, alpha: float = 0.05
) -> tuple[float, float]:
    return bootstrap_ci(diffs, iters=iters, alpha=alpha, seed=seed)


def render_compare_html(
    a: dict[str, object], b: dict[str, object], title: str = "Frontier Evals Compare"
) -> str:
    a_results = {r["case_id"]: r for r in a.get("results", [])}
    b_results = {r["case_id"]: r for r in b.get("results", [])}
    overlap = sorted(set(a_results) & set(b_results))
    diffs = [float(a_results[c]["score"]) - float(b_results[c]["score"]) for c in overlap]
    ci_lo, ci_hi = _paired_bootstrap_ci(diffs, seed=0) if diffs else (math.nan, math.nan)

    def extract(run: dict[str, object]) -> tuple[str, dict[str, object], dict[str, object]]:
        meta = run.get("meta", {})
        summary = run.get("summary", {})
        return (
            str(meta.get("model", "")),
            summary.get("overall", {}),
            summary.get("by_category", {}),
        )

    name_a, overall_a, cat_a = extract(a)
    name_b, overall_b, cat_b = extract(b)
    cats = sorted(set(cat_a.keys()) | set(cat_b.keys()))

    rows = []
    for c in cats:
        xa = cat_a.get(c, {})
        xb = cat_b.get(c, {})
        ma = float(xa.get("mean_score", math.nan))
        mb = float(xb.get("mean_score", math.nan))
        pa = float(xa.get("pass_rate", math.nan))
        pb = float(xb.get("pass_rate", math.nan))
        rows.append(
            "<tr>"
            f"<td>{html_escape(c)}</td><td>{ma:.3f}</td><td>{mb:.3f}</td><td>{(ma - mb):+.3f}</td>"
            f"<td>{pa * 100:.1f}%</td><td>{pb * 100:.1f}%</td><td>{(pa - pb) * 100:+.1f}%</td>"
            "</tr>"
        )

    oa = float(overall_a.get("mean_score", math.nan))
    ob = float(overall_b.get("mean_score", math.nan))
    return f"""<!doctype html><html><head><meta charset='utf-8'/><title>{html_escape(title)}</title>
<style>body {{ font-family: Arial, sans-serif; margin: 24px; }} table {{ width:100%; border-collapse: collapse; margin-top: 14px; }} th,td {{ border-bottom:1px solid #eee; padding:8px; text-align:left; }} th {{ background:#fafafa; }}</style>
</head><body>
<h1>{html_escape(title)}</h1><div><b>A:</b> {html_escape(name_a)} | <b>B:</b> {html_escape(name_b)}</div>
<div><b>Overall Δ mean:</b> {oa - ob:+.3f}</div>
<div><b>Paired bootstrap CI (overlap case score deltas):</b> [{ci_lo:.3f}, {ci_hi:.3f}] (n={len(overlap)})</div>
<table><thead><tr><th>category</th><th>A mean</th><th>B mean</th><th>Δ mean</th><th>A pass</th><th>B pass</th><th>Δ pass</th></tr></thead>
<tbody>{"".join(rows)}</tbody></table></body></html>"""
