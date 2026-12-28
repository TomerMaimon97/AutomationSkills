# AutomationSkills

[![CI](https://github.com/TomerMaimon97/AutomationSkills/actions/workflows/ci.yml/badge.svg)](https://github.com/TomerMaimon97/AutomationSkills/actions/workflows/ci.yml)

A test automation showcase in Python and Playwright, covering UI, API, accessibility and load testing.

**Status:** the first API and UI tests run in parallel, with an Allure report. [Test Runner](https://automation-test-runner.vercel.app), our website for test cases, bugs and results, is online; see the [status](.claude/STATUS.md).

## What it tests

- **[Toolshop](https://practicesoftwaretesting.com)**: a demo tool shop with a web UI and a [documented REST API](https://api.practicesoftwaretesting.com/api/documentation). It is the main target because one product covers every kind of test here.
- **[SauceDemo](https://www.saucedemo.com)**: a widely used practice shop. It shows that the framework is not tied to one site.

| Environment | Toolshop | SauceDemo |
|---|---|---|
| `staging` | Stand-in: a hosted version with bugs on purpose | Not available |
| `preprod` | A private Docker copy, not public | Not available |
| `prod` | The live public site, safe tests only | The live public site, safe tests only |

## Set up

You need [uv](https://docs.astral.sh/uv/getting-started/installation/).

```bash
uv sync
uv run pre-commit install
uv run pytest tests/unit
```

## Run the tests

```bash
uv run python -m playwright install chromium
uv run pytest tests/api tests/ui -n 2 --alluredir artifacts/allure-results --clean-alluredir
npx allure@3.34.1 awesome --single-file -o artifacts/report artifacts/allure-results
```

This tests the live Toolshop. Add `--env staging` for the version with bugs, or `--env preprod` for the [private copy](test_runner/docker/preprod/README.md). Open `artifacts/report/index.html` to see the report. It needs Node.js.

To use the third-party Claude skills as well, run `uv run python -m scripts.install_skills`.

Two kinds of test need more:

- **Load:** `uv run pytest tests/stress --env preprod`. It runs only against the private copy.
- **Database:** start `docker compose -f test_runner/docker/database/compose.yaml up -d --wait` and set `DATABASE_URL` as in `.env.example`. Without it, the database test is skipped.

## Playwright abilities

Tests control and watch the browser's network through one class, [`BrowserNetwork`](utilities/integrations/playwright_utils/playwright_network.py):

- **Capture traffic:** catch every request to an address during a step, with its method, path and status, and attach the list to the report. Queries, headers and bodies are left out, because reports are public. The [home page search test](tests/ui/toolshop/test_home_page.py) uses it to check that one search sends one successful request.
- **Mock answers:** replace the API's answer, or break the connection, to test errors and rare data.
- **Hold requests:** delay an answer, to test what happens when it arrives late.
- **Guard live sites:** stop every request that could change something, except the ones a test allows.
- **Wait for traffic:** wait for a certain request or response, and check what it holds.

## Layout

| Path | Contents |
|---|---|
| `config/` | Sites, environments and suites |
| `src/` | `pages` (page objects, with load scenarios in `pages/load`), `backend` (API pages) and `shared` (settings and rules) |
| `utilities/` | Verifications, and `integrations`, the only code that calls outside tools such as Playwright and Allure |
| `tests/` | Tests by type, with fixtures in `tests/fixtures/` |
| `test_runner/` | The Test Runner website, its server and its Docker files |
| `resources/` | Texts, test data, and `starting_data.yaml` with every test case and bug |
| `.claude/` | Claude Code skills and agents |

## Licence

MIT for this repository. Toolshop and SauceDemo belong to their owners and have their own terms.
