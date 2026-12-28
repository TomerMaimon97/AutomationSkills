# AutomationSkills: test automation showcase

## Context

A from-scratch Python Playwright repo that shows off QA automation skills: parallel UI and API tests, network checks, accessibility, load tests and Allure reports. A website called **Test Runner** manages the test cases, runs the tests and shows the results. Claude skills and agents help grow the suite.

- **Success:** a visitor opens the site, browses results, signs in, picks an environment and suite, runs it on their own PC or on the server, and watches it through to an Allure report.

## Decisions

| Topic | Decision |
|---|---|
| Website under test | **Toolshop**: https://practicesoftwaretesting.com, an Angular online tool shop |
| API under test | **Toolshop REST API**: https://api.practicesoftwaretesting.com ([docs](https://api.practicesoftwaretesting.com/api/documentation), 57 documented paths) |
| Local run | Uses the **visitor's own PC** and reports its CPU and RAM |
| Remote run | Uses the server, one run at a time, **at most 2 tests in parallel** |
| Access | Anyone can view; login needed to run |
| Test cases | Managed on the website, whose **database is the master copy**. Tests in Git carry only the case ID. Only the owner, and Claude with the owner's token, can edit |
| Claude access | An **MCP endpoint**, not a CLI: Claude uses it directly, and one interface is less to build and secure |
| Hosting | **Vercel** for the website and its FastAPI server, **Supabase** for the database, login and report files. Remote test runs still need a separate Linux machine with Docker, not chosen yet. Everything works on a developer PC first |

**Details**
- Login uses Supabase Auth with Google or GitHub. Any signed-in user can run locally, or run the smoke suite remotely with one queued run each. Only the owner can run the other remote suites, preprod or load tests.
- Results from a visitor's PC are visible only to them and the owner. Public pages show server runs.
- The site uses React 19, TypeScript and Astryx, because Astryx is React-only. The server is FastAPI with Postgres, with no Redis or separate queue service.

### Will examiners know the site?

Toolshop is well established among testers. It is listed in Ministry of Testing's [practice sites wiki](https://club.ministryoftesting.com/t/products-places-apps-and-websites-to-practice-software-testing-wiki/66651), Evil Tester's [practice guide](https://apichallenges.eviltester.com/practice-sites/apps/toolshop) and [awesome-sites-to-test-on](https://github.com/BMayhew/awesome-sites-to-test-on). It isn't the most famous: a GitHub search finds about 190 repos for it and 21,000 for [SauceDemo](https://www.saucedemo.com).

- **Main site: Toolshop.** SauceDemo has no documented public API to test, so it can't show the full range.
- **Small second site: SauceDemo**, about five UI smoke tests (login, sort, cart, checkout, locked-out user). Every examiner should recognise it, and it proves the framework isn't tied to one site. It is prod only; its other environments show "Not available".
- The README and website open with one line on what each site is and why it was chosen.

### Environments

These are the example website's environments. The picker always shows all three and says whether each really exists. Toolshop publishes no official staging or preprod, so the site never implies it does.

| Toggle | Label shown | Target | Allowed tests |
|---|---|---|---|
| `staging` | "Demo stand-in: hosted buggy version" | https://with-bugs.practicesoftwaretesting.com | Functional suites. Failures are expected; never blocks CI |
| `preprod` | "Not public: private copy", or "Not available" when none is running | Private Docker copy | Everything, and the only target for load, contract fuzzing and admin changes |
| `prod` | "Exists: live public site" | https://practicesoftwaretesting.com | Only tests marked `prod_safe`, with low parallelism |

- **Availability:** each environment file declares `exists`, `stand_in` or `unavailable`, and a health check shows whether it is up. Unavailable ones stay visible but can't be run.
- **Different features:** the buggy API documents 41 paths and the normal one 57. Each environment file lists its features, and tests needing a missing one are skipped with a reason.
- **Licence:** Toolshop may be run privately for non-commercial use, but not hosted publicly or used to provide services to third parties. Preprod therefore has no public port and only the owner can use it. Ask Testsmith for permission before opening it further.
- **Local + preprod:** offered only when the visitor's PC has its own copy running.

## Repo structure

```
config/sites/<site>/*.yaml   one file per environment: URLs, features, allowed suites, parallel limits
config/suites.yaml           the only suites Test Runner may run
src/
  backend/{pages,types}      API pages and their data types
  frontend/{pages/base,components}
  shared/                    settings and rules
utilities/                   verifications and helpers any test can use
  integrations/              our classes around outside tools, one folder per tool; nothing else imports them
tests/{unit,api,contract,ui,e2e,accessibility,stress}
tests/fixtures/              pytest plugins loaded by tests/conftest.py
test_runner/{server,runner,web,docker}   everything Test Runner needs
documents/{srs,plans}   resources/   scripts/
.claude/{skills,agents}   .github/workflows/   CLAUDE.md   pyproject.toml
```

## Test framework

- **Tooling:** uv with a lockfile, Python 3.12, Ruff, mypy strict and pre-commit. CI runs the same checks.
- **Size limits:** `scripts/check_size.py` warns above 500 lines per file, and fails above 700 lines per file or 50 per function. Ruff counts statements, not lines, so it can't do this.
- **Settings:** `pydantic-settings` loads the YAML chosen by `--site` and `--env`. Secrets come only from environment variables.
- **Playwright practice:** role and test-id locators, auto-waiting assertions, no sleeps, a new context per test, saved login per worker, API-based setup, and traces kept on failure.
- **Parallel:** `pytest-xdist`, starting at 4 workers on an 8-thread PC. Each test makes its own data. Seeded accounts are never modified or used for failed-login tests.

| Scope | What it shows |
|---|---|
| API | CRUD, login and roles, negative cases, response models |
| Contract | Schemathesis against the API spec |
| UI | Search, filters, cart, login, checkout, admin; Firefox and WebKit for smoke. Also mocked responses, simulated errors and slowness, captured traffic, UI-to-API data match |
| E2E | API setup, UI purchase, API check of the invoice |
| Accessibility | axe-core through `pytest-playwright-axe`, with a reviewed list of known issues |
| Load | Locust in its own process, started and checked by a pytest test; code refuses any target except preprod |

Allure 3 builds the reports with history and needs Node, not Java. Each test carries its requirement ID, which also produces an SRS coverage table.

## Test Runner

```
Browser ── site + API (Vercel) ◄── server runner   (2 tests max)
                               ◄── visitor's runner (their PC, outbound only)
```

**Run screen**
```
Run on   (•) My computer  ( ) Server: slow, 2 tests max
Site     [Toolshop] [SauceDemo]          Suite [Smoke v]
Target   [Staging: stand-in] [Preprod: not available] [Prod: exists]
My PC    Connected · 8 threads · 20 GB  [Run]
──────────────────────────────────────────────
12/40 passed · 1 failed    CPU 61%   RAM 7.2 GB
live log …                 [Allure report] [Trace]
```

- **Same runner both ways:** a browser can't start tests on a PC, so choosing "My computer" shows one `uvx` command with a short-lived pairing code. It downloads the pinned release, connects out to the server and waits for jobs.
- **What the runner reports:** progress, logs, results, and CPU and RAM sampled with `psutil`.
- **Safety:**
  - The server sends only site, environment and suite names, or test case IDs, never a path or command. The runner checks the names against its own config and the IDs against its own tests.
  - Pairing codes work once, and tokens are limited to one user and can be revoked.
  - Uploads from visitors are untrusted: size limits, safe unzipping, and reports served in a sandbox so they can't read a login session.
- **Failure handling:** cancel, timeout, and a lost-runner state when check-ins stop.

## Test case management

**Pages**

```
Test cases                               [New case] [Import] [Export]
Search…   Site v  Page v  Level v  Tag v  Status v  Automation v
ID       Title                           Tags             Automation  Last result
TC-0001  Search returns only matches     happy, smoke     Automated   Passed
TC-0011  Hostile search text is harmless security         Automated   Passed
TC-0013  Sort by price                   happy            Planned     Not run
Selected: 2   [Add to suite] [Run]
```

- **Test cases:** list, filters, and a page per case with its fields, change history and past results.
- **Suites:** named, ordered sets of cases, built by hand.
- **Runs:** run a suite's automated cases, and record passed, failed, blocked or skipped with a note for manual ones. Both appear in one result.
- **Bugs:** a bug tracker with a list, filters and a page per bug: severity, status, environments, steps to reproduce, expected and actual result, linked test cases and change history. It starts with the known defects in `documents/srs`.
- **Coverage:** share of cases automated, and requirements with no case.

**Fields of a case**

| Group | Fields |
|---|---|
| Identity | ID (given by the server, never reused), title, description |
| Where | Site, page, level (API, UI, end-to-end and so on), environments |
| Sorting | Tags, priority, requirement IDs |
| Content | Preconditions, test data, steps, each with an expected result |
| State | Draft or ready, and archived or not |
| Automation | Planned, not planned or not worth automating. "Automated" is not a choice: it shows when a test is linked |
| Set by the system | Linked test, last result, author (owner or Claude), dates, version |
| Bugs | The bugs that name this case. The link is stored in the bug |

- **Starting tags:** happy path, negative, edge, state, failure, security (cyber security), accessibility, compatibility, load, stress, smoke. The owner can add more.
- **Archive instead of delete**, so old results keep their case.

**Link with the code**
- After checks pass on `main`, CI sends the ID, test name and markers of every collected test. Only this sync can set or remove "Automated", so the label is always true.
- An ID that the website doesn't know becomes a draft case. This also imports the first 12, whose details Claude then fills in from the test plans.
- **Running chosen cases:** a job may now carry case IDs as well as a suite name, but still never a path or command. The runner accepts only IDs it finds in its own tests, and the `prod_safe`, `intrusive`, worker and load rules still apply.
- **Who can run:** custom suites run on the server for the owner only. Signed-in users can run them on their own PC.

**Claude access**
- An MCP endpoint in the FastAPI server uses the same service classes and checks as the website.
- **Tools:** search, read, create and update cases; archive a case; create and update suites; start a run; read results; record a manual result.
- The owner creates a token on the website. It has read or write scope, an expiry date and can be revoked. It is stored as `TEST_RUNNER_TOKEN`, listed in `.env.example` and read by `.mcp.json`. CI gets a separate token that can only sync.
- Each change is saved with its author and can be undone. An update based on an old version is refused, so Claude and the owner can't overwrite each other.

**Savings message**
- The home page says Test Runner replaces paid test management tools. A small calculator multiplies team size by the chosen tool's list price.
- Each price shows its source and the date it was checked, and lives in one YAML file under `test_runner/`. The page says that some tools have free plans, and that hosting and upkeep are not included.
- Prices found on 2026-12-28, per user per month:

| Tool | Price | Source |
|---|---|---|
| Tuskr | From $9 | Third-party listings; its own page could not be read, so confirm before publishing |
| TestRail | From $22, billed yearly | [Official page](https://www.testrail.com/pricing/) |
| Qase | $35 billed yearly, $42 monthly; free for up to 4 users | [Official page](https://qase.io/pricing) |

**Left out of the first version:** comments, assignees, file attachments, custom fields and separate workspaces per user. With one editor they add little.

## Free services

Limits were read from each provider's pricing or docs page on 2026-12-28. Some may still ask for a payment card at sign-up; most pages don't say.

| Service | Job here | Free allowance |
|---|---|---|
| **[Supabase](https://supabase.com/pricing)** | Database for test cases, suites, runs and history; Google and GitHub login; Allure reports, traces and videos | 500 MB database, 50,000 monthly users, 1 GB of files, 5 GB of downloads. Pauses after 7 quiet days |
| **[Vercel](https://vercel.com/docs/functions/limitations)** | Hosts the website and the FastAPI server | Requests up to 300 seconds, one scheduled job run a day |
| **[Cloudflare Turnstile](https://developers.cloudflare.com/turnstile/plans/)** | Bot check before starting a run | Unlimited checks |
| **[Sentry](https://sentry.io/pricing/)** | Errors in the site and API | 5,000 errors, one user |
| **[Grafana Cloud](https://grafana.com/pricing/)** | Load-test and server charts | 10,000 metric series, 14 days |
| **[GitHub Actions](https://docs.github.com/en/billing/concepts/product-billing/github-actions) and Packages** | CI, nightly runs, runner images | Free for this public repo |

- **Why Supabase and Vercel:** the owner's choice. Two accounts replace Neon, Firebase, and Cloudflare Pages, Tunnel and R2.
- **Pausing:** a daily scheduled job makes a small database query. This should keep the project awake, but Supabase does not promise it.
- **Private tables:** Supabase can offer tables directly to anyone with the publishable key. Ours are in a private `test_runner` schema with row-level security and no policies. The browser uses Supabase only to sign in; all data goes through our API.
- **Live progress is still open.** Vercel may run several short-lived copies of the server, so progress cannot live in its memory. Decide where it lives before building the runner.
- **Reports:** each Allure report is one self-contained file in Supabase Storage, opened by an expiring link on a different domain from the site. Files are deleted after 30 days.
- **Skipped on purpose:** Firestore, Cloudflare D1 and Redis would only duplicate the services above.
- **Works without keys:** local development uses Postgres in Docker, a sign-in that exists only in the local start file, and disk storage. Sentry, Grafana and Turnstile switch off when their keys are missing.
- **Secrets:** `.env` is git-ignored and `.env.example` documents every key. CI uses GitHub Secrets, and a secret scan runs before each commit. Only public browser settings reach the website build.
- **Free server option:** [Oracle Always Free](https://docs.oracle.com/en-us/iaas/Content/FreeTier/freetier_topic-Always_Free_Resources.htm) gives 2 Arm cores and 12 GB RAM, enough for the slow remote mode. Oracle may reclaim idle machines. Toolshop's UI and API images are Intel/AMD-only, so preprod there would need slow emulation; an Intel/AMD server is the better fit if preprod must run on it.

## Claude skills and agents

**Third-party.** Each one's source is reviewed and its version pinned before enabling it at project level.

| Name | Use here |
|---|---|
| [Hallmark](https://github.com/Nutlope/hallmark) | Sets the site's design direction at the start |
| [Astryx](https://github.com/meta/astryx) | Component library and its agent setup; beta, so pinned |
| [Hairline](https://github.com/lucasmarkes/hairline) | Line illustrations for empty states. |
| [21st](https://21st.dev/mcp) | Layout ideas only, so we don't mix two component libraries; needs a free API key |
| [unslop](https://github.com/heydamir/unslop) | Final UI review. |
| [Ponytail](https://github.com/DietrichGebert/ponytail) | Keeps code small; must not cut types, tests, security or accessibility |
| graphify, RTK | Already installed. Refresh the graph after each phase; use `rtk proxy` when full test output is needed |
| Superpowers, Trail of Bits | Already installed. Planning, TDD, review and security checks |

**Ours.** Playwright's own planner, generator and healer appear to support only JS/TS, so these are Python versions.

- **Agents:** `srs-analyst`, `test-planner`, `api-test-developer`, `frontend-test-developer`, `performance-tester`, `failure-triager`, `test-reviewer`.
- **Skills:** `/analyze-srs`, `/plan-tests`, `/write-tests`, `/run-suite`, `/triage-failures`.
- **Flow:** SRS → numbered requirements → test plan → tests → review → triage. The triager sorts failures into product bug, test bug, flaky or environment. It may not weaken an assertion to get a pass.

## Build order

Each phase is a branch and a pull request.

1. **Foundation:** layout, tooling, settings, CI, `CLAUDE.md`, third-party skills.
2. **Two early risk checks:**
   - Run Toolshop privately in Docker, with ports bound to `127.0.0.1`. Its UI and API images are Intel/AMD-only but its web server image is Arm-only, so this repo supplies its own web server config. Confirm that a browser in a container can reach its API, since the UI may expect `localhost`.
   - Confirm Schemathesis can read Toolshop's OpenAPI 3.2 spec. If not, test a converted 3.1 copy.
3. **Thin slice:** one API, one UI and one network test, in parallel, with Allure.
4. **Agents and SRS:** our agents and skills, plus an SRS in our own words. Use them to write the remaining tests, which also proves they work.
5. **Full coverage:** every scope in the table above, plus the SauceDemo smoke tests.
6. **Test Runner**, server and website together, in slices. Each slice gets its own plan and is usable when it is done:
   1. Test cases and bugs: database, API, owner login, list, detail and editing. Deployed at the end of the slice.
   2. Suites and manual results.
   3. CI sync and the MCP endpoint.
   4. Runner: pairing, queue, limits and live runs.
   5. Reports, coverage, CSV import and export, and the savings message.
7. **Finish the website:** Hallmark direction and unslop review across all pages, and full Playwright and axe coverage.
8. **Deployment of the rest:** server runner in Docker, Turnstile, Sentry, Grafana, and a README with screenshots.

Only remote test runs need the separate machine.

## Security of Test Runner

No site can be proven completely secure. Each protection below has a test or a release check, and nothing is released while one fails.

| Threat | Protection |
|---|---|
| Stolen or forged login | Google and GitHub only, so we never hold a password. The server checks each token's signature, issuer, audience and expiry, and accepts only two public-key algorithms. Tokens are short-lived. They are sent in a header, not a cookie, so another site cannot use them |
| Someone else editing | One owner, matched by user ID and not by email. Without a configured owner, nobody can write |
| Database injection | Queries are fixed text and values travel separately; the type checker enforces it. The database user reaches only our tables |
| Script injection | The site shows text as text, and a strict content security policy blocks other scripts |
| Denial of service | Vercel filters network-level attacks. A firewall rule and the server both limit requests per address. Public answers are cached, so floods rarely reach the database. Request size, text length, page size and query time are all capped |
| Leaks | Errors never show queries, addresses or tokens. API documentation pages are off online. Tables are not reachable with the browser's key |
| Local sign-in used online | It is in a separate start file that accepts only this computer's address and a local database |
| Vulnerable packages | Versions are locked and scanned in CI |

**What remains:** a very large attack could still use up the free allowance and take the site offline for a while, without exposing or changing data. The owner's Google or GitHub account is the key to the site, so it needs two-factor sign-in.

## Release gates

Security and quality checks for everything we deploy, added in the phase that builds the thing they check.

| When | Checks |
|---|---|
| Before each merge | Lint, types, unit tests and the secret scan, already in place. From phase 6: a scan for vulnerable dependencies and a static security scan |
| Test Runner tests, phases 6-7 | Signed-out and wrong-user access; reused and expired pairing codes; unknown site, environment and suite names; oversized uploads and archives that escape their folder; hostile reports; cancel, timeout and a lost runner. For test cases: visitors can't edit; expired, revoked and read-only tokens can't write; the sync token can only sync; scripts in case text are shown as text; exported CSV can't run formulas; unknown case IDs are refused |
| Before release, phase 8 | Container image scan, security headers, strict cross-origin rules, least-privilege tokens and `/security-review` |
| After release | Smoke test of the live site, a check that signed-out users cannot start runs, and a rollback that has been tried |

## Verification

- **Every phase:** `uv run pre-commit run --all-files`, `uv run mypy .`, `uv run pytest tests/unit`, and green CI.
- **Parallel:** the suite passes with `-n 0` and `-n 4`, and three repeat runs on preprod give the same results.
- **Catches real bugs:** staging fails on at least one confirmed Toolshop bug that prod passes.
- **Guards:** Locust refuses staging and prod, and an unmarked test can't run on prod.
- **Test Runner:** complete one local and one remote run from the browser. Check that remote never exceeds 2 tests, that local shows the PC's own CPU and RAM, and that cancel and a killed runner are both handled.
- **Test cases:** Claude creates a case through MCP and it appears on the website. Adding its ID to a test and merging turns it to "Automated". A mixed suite shows automated and manual results together.
- **Environment picker:** all three always appear with the right label, and preprod can't be run when no copy is up.
- **No keys:** a fresh clone with an empty `.env` runs the tests and Test Runner locally.
- **Security:** signed-out users can't start runs, users can't see each other's local results, and a malicious report upload can't run script on the main site. Finish with `/security-review`.
- **Agents:** give `srs-analyst` a small unseen SRS and take it through to a passing, reviewed test.
