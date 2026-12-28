---
name: run-suite
description: Use when asked to run tests, a suite or a smoke check against Toolshop or SauceDemo, or to compare results between staging, preprod and prod.
argument-hint: "<suite> [site] [environment]"
---

# Run a suite

1. Read the suite in `config/suites.yaml` for its paths and markers.
2. Read `config/sites/<site>/<environment>.yaml`. Stop and say so if the environment is `unavailable`. pytest itself refuses a suite that the environment does not offer or that has no tests yet.
3. Run. An added `-m` narrows the suite further:

```bash
uv run pytest --suite <suite> --site <site> --env <environment> -n <workers> --alluredir artifacts/allure-results --clean-alluredir
```

4. Build the report as one file, `artifacts/report/index.html`:

```bash
npx --yes allure@3.34.1 awesome --single-file -o artifacts/report artifacts/allure-results
```

- `<workers>` is the environment's `max_workers`, or fewer if asked. More is refused, because the sites belong to other people.
- `load` runs alone and without `-n`, so nothing else affects its times. It runs only where the environment file has `load`, whose limits also apply to `--users`, `--spawn-rate` and `--run-time`.
- Defaults: site `toolshop`, environment `prod`, which runs only `prod_safe` tests. Say when you used a default.

Report the target, the counts passed, failed and skipped, and each skip reason. A run where everything was skipped is not a pass. For failures, use triage-failures. Failures on Toolshop staging can be correct, because it has bugs on purpose.
