# Tutorial: adding a new eval

1. Copy `frontier_evals/contrib/template_suite.jsonl` and adapt prompts/expected fields.
2. Create corresponding manifest file with version and description.
3. If your output format is new, add a scorer and connect `meta.format` to scorer dispatch.
4. Run:

```bash
frontier-evals run --model dummy --suites capability,<your_suite> --out out/new_eval.json
```

5. Confirm report generation:

```bash
frontier-evals run --model dummy --suites <your_suite> --out out/new_eval.json --html out/new_eval.html
```
