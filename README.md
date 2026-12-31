<p align="center">
  <img src=".github/readme/banner.svg" width="100%" alt="AutomationSkills: test automation in Python and Playwright, with a home for every test case and bug. Inspector Hoot, an owl detective, looks through a magnifying glass while UI, API, accessibility and load tests are ticked off.">
</p>

<p align="center">
  <img alt="Python 3.12" src="https://img.shields.io/badge/Python-3.12-ff6b2c?style=flat-square&labelColor=1a1614&logo=python&logoColor=white">
  <img alt="pytest" src="https://img.shields.io/badge/pytest-9-ff6b2c?style=flat-square&labelColor=1a1614&logo=pytest&logoColor=white">
  <img alt="Playwright" src="https://img.shields.io/badge/Playwright-browser_tests-ff6b2c?style=flat-square&labelColor=1a1614">
  <img alt="mypy strict" src="https://img.shields.io/badge/mypy-strict-ff6b2c?style=flat-square&labelColor=1a1614">
  <a href="LICENSE"><img alt="MIT licence" src="https://img.shields.io/badge/licence-MIT-ff6b2c?style=flat-square&labelColor=1a1614"></a>
</p>

<p align="center">
  <b><a href="https://automation-test-runner.vercel.app">Open Tomer Test Runner</a></b>
  &nbsp;·&nbsp; <a href="#run-the-tests">Run the tests</a>
  &nbsp;·&nbsp; <a href="#quick-start">Quick start</a>
</p>

A test automation project that covers a web shop from its API to its checkout page, and records what it finds. The tests are in this repository. The test cases, bugs and results are on **Tomer Test Runner**, a website built here for that purpose.

## At a glance

| 205 | 189 | 61 | 3 |
|:---:|:---:|:---:|:---:|
| test cases | of them automated | bugs recorded, with steps to reproduce | sites tested |

The automated cases are 110 UI, 66 API, 9 accessibility, 3 end-to-end tests and 1 load test. Another 204 unit tests check the framework and the website's server.

## What it tests

- **[Toolshop](https://practicesoftwaretesting.com)** is the main target: a demo shop with a web UI and a [documented REST API](https://api.practicesoftwaretesting.com/api/documentation).
- **[SauceDemo](https://www.saucedemo.com)** is a well-known practice shop. It shows that the framework is not tied to one site.
- **[Tomer Test Runner](https://automation-test-runner.vercel.app)** is our own website, tested with the same framework.

One option chooses the site and another the environment. For the two shops:

| Environment | Toolshop | SauceDemo |
|---|---|---|
| `staging` | A hosted version with bugs on purpose | Not available |
| `preprod` | A private Docker copy | Not available |
| `prod` | The live public site, safe tests only | The live public site, safe tests only |

## What the tests can do

| Kind | What it covers | Example |
|---|---|---|
| **UI** | Search, filters, forms, cart and checkout in a real browser | [Home page](tests/ui/toolshop/test_home_page.py) |
| **API** | Data, roles, limits and refused requests | [Cart](tests/api/toolshop/test_cart_page.py) |
| **End-to-end** | A new customer registers, buys a product and finds the invoice | [Customer journey](tests/e2e/toolshop/test_register_page.py) |
| **Mocked traffic** | Answers the real shop rarely gives, such as an empty list | [Category page](tests/ui/toolshop/test_category_page.py) |
| **Accessibility** | axe-core scans for severe problems | [Product page](tests/accessibility/toolshop/test_product_page.py) |
| **Security** | Access to other people's data, hostile input, closed pages | [Accounts](tests/api/toolshop/test_account_page.py) |
| **Load** | Several visitors searching at once, on the private copy | [Products](tests/stress/toolshop/test_products_page.py) |

### Control over the network

Tests watch and control the browser's traffic through one class, [`BrowserNetwork`](utilities/integrations/playwright_utils/playwright_network.py):

- **Capture traffic:** list every request to an address during a step, with its method, path and status, and attach the list to the report. Queries, headers and bodies are left out, because reports are public. The [home page search test](tests/ui/toolshop/test_home_page.py) uses it to check that one search sends one successful request.
- **Mock answers:** replace the API's answer, or break the connection, to test errors and rare data.
- **Hold requests:** delay an answer, to test what happens when it arrives late.
- **Guard live sites:** stop every request that could change something, except the ones a test allows.
- **Wait for traffic:** wait for a certain request or response, and check what it holds.

## Run the tests

Install the project once, as in the [quick start](#quick-start). Every command tests the live Toolshop unless it names another site or environment. On live sites, tests that are not marked as safe are skipped.

**UI tests**

```bash
uv run pytest tests/ui                              # Toolshop
uv run pytest tests/ui --site saucedemo             # SauceDemo
uv run pytest tests/ui --headed --slowmo 500        # watch the browser, half a second per action
```

**API tests**

```bash
uv run pytest tests/api
uv run pytest tests/api --env staging               # the version with bugs on purpose
```

**Tests with mocked traffic**

```bash
uv run pytest tests/ui/toolshop/test_category_page.py
```

**Accessibility tests**

```bash
uv run pytest tests/accessibility
```

**Security tests**

```bash
uv run pytest --suite security
uv run pytest --suite security --env preprod        # with the attack-style tests
```

**Penetration tests**, a showcase that runs only against the private copies

```bash
uv run pytest --suite cs --env preprod                       # Toolshop
uv run pytest --suite cs --site test_runner --env preprod    # Test Runner
```

These forge tokens, tamper with prices and run an OWASP ZAP scan. They never touch a public or deployed site, and the ZAP scan is skipped unless its Docker image is present.

**Smoke tests**, a small set that proves the main paths work

```bash
uv run pytest --suite smoke
```

**One test case**, by its ID in Test Runner

```bash
uv run pytest --testcase TC-0266 --site saucedemo
```

**Unit tests** of the framework and the server

```bash
uv run pytest tests/unit
```

End-to-end and load tests need the private copy of Toolshop, which runs in Docker:

```bash
docker compose -f test_runner/docker/preprod/compose.yaml up -d --wait
```

**End-to-end tests**

```bash
uv run pytest tests/e2e --env preprod
```

**Load tests**

```bash
uv run pytest --suite load --env preprod            # 5 visitors for 20 seconds
uv run pytest --suite load --env preprod --users 20 --spawn-rate 5 --run-time 60
```

### Flags

Add these to any command that they fit.

| Flag | What it changes | Example |
|---|---|---|
| `--site` | Site: `toolshop` (default), `saucedemo` or `test_runner` | `--site saucedemo` |
| `--env` | Environment: `prod` (default), `staging` or `preprod` | `--env staging` |
| `--suite` | Runs a set from [`suites.yaml`](config/suites.yaml) instead of a folder | `--suite smoke` |
| `--testcase` | Runs the test of one case. Can be repeated | `--testcase TC-0002` |
| `--retries` | Repeats a failed test, at most 3 times. Off by default, because it can hide unstable tests | `--retries 1` |
| `--users` | Load: visitors at the same time, at most 50 | `--users 20` |
| `--spawn-rate` | Load: visitors who arrive per second. All at once by default | `--spawn-rate 5` |
| `--run-time` | Load: length in seconds, at most 300 | `--run-time 60` |

The usual load and its limits are in [`preprod.yaml`](config/sites/toolshop/preprod.yaml).

These come with pytest and Playwright:

| Flag | What it does | Example |
|---|---|---|
| `-n` | Runs tests in parallel, at most 2 at a time on live sites | `-n 2` |
| `-k` | Runs tests with this word in their name | `-k search` |
| `-m` | Runs tests with this mark | `-m "security and not intrusive"` |
| `--headed` | Shows the browser | `--headed` |
| `--slowmo` | Slows each action down, in milliseconds | `--slowmo 500` |
| `--browser` | Chooses the browser. The tests are maintained for Chromium; install others with `playwright install` | `--browser firefox` |
| `--device` | Imitates a phone or tablet | `--device "iPhone 13"` |
| `--video` | Records the browser | `--video on` |
| `--tracing` | Records every step for Playwright's viewer | `--tracing on` |

Videos and traces are saved in `artifacts/test-results`. They can show passwords and tokens, so do not share them.

## How it is built

<p align="center">
  <img src=".github/readme/architecture.svg" width="100%" alt="Four layers, from top to bottom. Tests say what to check. Pages know how each page and API works. Integrations wrap Playwright, axe-core and Locust. Sites are Toolshop, SauceDemo and Test Runner. Inspector Hoot looks at them through a magnifying glass.">
</p>

- **Page Object Model everywhere.** Page objects, API pages, test data and tests are all organised by page.
- **One way to check.** Every check goes through `Verify`, which waits for the browser and names what it checked.
- **Tools stay replaceable.** Only [`utilities/integrations`](utilities/integrations) may import Playwright, Locust and the other test tools. Ruff rejects them anywhere else.
- **Strict types.** mypy runs in strict mode over all Python code.

The result is a test that reads like its test case:

```python
@pytest.mark.smoke
@pytest.mark.prod_safe
@pytest.mark.testcase("TC-0266")
def test_standard_user_opens_the_products(sauce: SauceDemoManager) -> None:
    sauce.ui.login.open()
    sauce.ui.login.sign_in(STANDARD_USER)

    Verify.page(sauce.ui.page).is_at(sauce.ui.inventory.path)
    Verify.element(sauce.ui.inventory.title, Check.PAGE_TITLE).has_texts([INVENTORY_TITLE])
    Verify.element(sauce.ui.inventory.product_names.first, Check.PRODUCTS).is_visible()
```

## Tomer Test Runner

<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset=".github/readme/dashboard-dark.png">
    <img src=".github/readme/dashboard-light.png" width="100%" alt="The dashboard of Tomer Test Runner: an introduction, a menu of its sections, and the number of test cases, automated cases, open bugs and tests in the latest run. Inspector Hoot stands in the corner.">
  </picture>
</p>

<p align="center"><sub><a href="https://automation-test-runner.vercel.app">The dashboard</a> on 31 December 2026.</sub></p>

- **Test cases and bugs** with search, filters and a full history of changes
- **Test runs** uploaded after they finish, with the result and error of every test
- **A dashboard** that shows what is automated on each site and how the latest runs ended
- **Test plans** that group the cases by goal, such as smoke, checkout or security, and show how much of each is automated. You can add your own
- **A launcher** where you choose a site, a suite and a browser, or the visitors of a load or stress test, watch the launch play, and download its reports: Allure, tests, accessibility, load or stress. It is a demo: the launch is simulated, and the page says so.
- **A map** of every site and its pages, with their cases and bugs
- **Inspector Hoot**, an owl detective who walks along every page, can be picked up and dropped, explains the page, and answers questions about cases, bugs and runs without AI.
- **AI summaries** of runs and failures, with daily limits.

The site online is open to everyone, without an account. You can add, edit and remove test cases, bugs and test plans. It is an example, so your changes stay in your own browser: nobody else sees them, and one button undoes them all. It runs on React, FastAPI and PostgreSQL, hosted on Vercel and Supabase.

## How we manage our tests

<p align="center">
  <img src=".github/readme/workflow.svg" width="100%" alt="Inspector Hoot, an owl detective, carries a card past four stations: test case, automated test, test run and bug.">
</p>

1. **Test case.** It is written in Test Runner first, with its steps and the requirement behind it, and gets an ID such as `TC-0266`.
2. **Automated test.** The test carries the same ID, so each one leads back to its case.
3. **Test run.** A finished run is uploaded, without secrets, screenshots or traces.
4. **Bug.** A real defect gets its own record, with steps to reproduce it and the cases it affects.

Git keeps a copy of all cases and bugs in [`starting_data.yaml`](resources/starting_data.yaml). [Unit tests](tests/unit/test_structure.py) fail when a test has no ID or when two tests share one.

## When a test finds a real bug

<p align="center">
  <img src=".github/readme/bug-chase.svg" width="100%" alt="Inspector Hoot runs after a small bug with a net.">
</p>

The test keeps the correct check. [`KnownDefect`](utilities/known_defect.py) marks only that check as failing because of a recorded bug:

```python
with KnownDefect(Defect.LOGIN_TOTP_COUNT):
    Verify.response(response).has_status(200)
```

The report then shows a known defect instead of a new failure. Once the site is fixed, the test fails, which tells us to remove the mark.

## Safe by design

- **Public sites get only safe tests.** A test must be marked as safe, or it is skipped there.
- **No real orders on public sites.** A guard stops any request that could place one, and fails the test that sent it.
- **Load and attack-style tests** run only against private copies.
- **Reports hide secrets**, and every commit is scanned for them.

## Built with Claude Code

The repository includes the [skills](.claude/skills) and [agents](.claude/agents) that help with the work:

| Step | Skill | Agent |
|---|---|---|
| Number the requirements | `/analyze-srs` | `srs-analyst` |
| Plan the tests | `/plan-tests` | `test-planner` |
| Write the tests | `/write-tests` | `api-test-developer`, `frontend-test-developer`, `performance-tester` |
| Review them | | `test-reviewer` |
| Run them | `/run-suite` | |
| Explain failures | `/triage-failures` | `failure-triager` |

## Technologies

| Purpose | Tools |
|---|---|
| Tests | Python 3.12, pytest, Playwright, axe-core, Locust, pandas, Allure |
| Code quality | mypy, Ruff, pre-commit, Gitleaks, uv |
| Test Runner's server | FastAPI, PostgreSQL, Pydantic, OpenRouter |
| Test Runner's website | React, TypeScript, Vite, Astryx, React Flow |
| Hosting and environments | Vercel, Supabase, Docker |

## Quick start

You need [uv](https://docs.astral.sh/uv/getting-started/installation/).

```bash
uv sync
uv run python -m playwright install chromium
uv run pytest tests/ui --site saucedemo
```

This runs the browser tests against the live SauceDemo. For every other kind of test, see [Run the tests](#run-the-tests).

<details>
<summary><b>Reports and checks</b></summary>

<br>

Build an Allure report of a run. It needs Node.js, and opens from `artifacts/report/index.html`.

```bash
uv run pytest tests/api tests/ui -n 2 --alluredir artifacts/allure-results --clean-alluredir
npx allure@3.34.1 awesome --single-file -o artifacts/report artifacts/allure-results
```

| Task | Command |
|---|---|
| Install the commit checks | `uv run pre-commit install` |
| Run all checks | `uv run pre-commit run --all-files` |
| Install the third-party Claude skills | `uv run python -m src.scripts.install_skills` |

</details>

<details>
<summary><b>Run Test Runner on your computer</b></summary>

<br>

You need Docker and Node.js. Set `DATABASE_URL` as [`.env.example`](.env.example) shows, then:

```bash
docker compose -f test_runner/docker/database/compose.yaml up -d --wait
uv run python -m src.scripts.update_database
uv run python -m src.scripts.import_records
npm --prefix test_runner/web ci
npm --prefix test_runner/web run build
uv run python -m test_runner.server.local
```

Open <http://localhost:8000>. With the same database running, `uv run pytest tests/unit` also runs the database tests, which are skipped otherwise.

</details>

<details>
<summary><b>Folders</b></summary>

<br>

| Path | Contents |
|---|---|
| [`tests/`](tests) | Tests by type, with fixtures in `tests/fixtures/` |
| [`src/`](src) | `pages` (page objects and load scenarios), `components` (shared widgets), `backend` (API pages) and `shared` (settings and rules) |
| [`utilities/`](utilities) | Verifications, the log, `security` for secrets and tokens, and `integrations` for outside tools |
| [`resources/`](resources) | Texts, test data, and `starting_data.yaml` with every test case and bug |
| [`config/`](config) | Sites, environments and suites |
| [`test_runner/`](test_runner) | The Test Runner website, its server and its Docker files |
| [`src/scripts/`](src/scripts) | Checks, database updates and uploads |
| [`.claude/`](.claude) | Claude Code skills and agents, and the [project status](.claude/STATUS.md) |

</details>

## Licence

MIT for this repository. Toolshop and SauceDemo belong to their owners and have their own terms.
