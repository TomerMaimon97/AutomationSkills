# AutomationSkills

Python Playwright showcase that tests Toolshop (UI and API) and SauceDemo (UI). Design: `documents/plans/2026-12-28-automation-showcase.md`.

@../documents/plans/STATUS.md

## Following the plan

- The approved plan is the source of truth. Before starting a phase, read its section, the related decisions and the Verification list.
- Work on the current phase in `STATUS.md`, in order. All work happens on `main`, at the owner's request: no feature branches or pull requests for now. Push only after the checks pass, and pull first, because other sessions may push too.
- A phase is done only when its checks have been run and pass. Record what was run; never tick an item on assumption.
- Update `STATUS.md` in the same commit as the work, so GitHub always shows real progress.
- If something forces a change to the plan, record it with the reason under "Changes from the plan". Ask the owner first if it affects scope, cost, security, public behaviour or a choice they made.
- New ideas that are not in the plan go under "Ideas for later", not into the current phase.
- Never run `git stash -u` or `git clean` here: both delete the owner's empty or untracked folders. Commit first, then switch branches.
- Commit and push after each finished piece of work. Never commit secrets; the repository is public.

## Commands

- Set up: `uv sync`, `uv run pre-commit install`, then `uv run python -m scripts.install_skills`
- All checks: `uv run pre-commit run --all-files`
- Unit tests: `uv run pytest tests/unit`
- Choose a target: `uv run pytest --site toolshop --env staging`
- Load test, preprod only: `uv run pytest tests/stress --env preprod`
- Database tests: `docker compose -f test_runner/docker/database/compose.yaml up -d --wait`, set `DATABASE_URL` as `.env.example` shows, then `uv run python -m scripts.update_database` and `uv run pytest tests/unit`. Without it they are skipped.
- Test Runner on this computer: with the same database, `uv run python -m scripts.import_records`, then `uv run python -m test_runner.server.local`
- Report: add `--alluredir artifacts/allure-results --clean-alluredir`, then `npx allure@3.34.1 awesome --single-file -o artifacts/report artifacts/allure-results`

## Skills and agents

| Step | Skill | Agent |
|---|---|---|
| Number the requirements | `/analyze-srs` | `srs-analyst` |
| Plan the tests | `/plan-tests` | `test-planner` |
| Write the tests | `/write-tests` | `api-test-developer`, `frontend-test-developer`, `performance-tester` |
| Review them | none | `test-reviewer` |
| Run them | `/run-suite` | none |
| Explain failures | `/triage-failures` | `failure-triager` |

These are ours and are kept in Git. Third-party skills are in `.claude/skills/outsource`, ignored by Git and restored with `uv run python -m scripts.install_skills`; their commands start with `/outsource:`. For the Test Runner website, `hallmark` sets the direction, `astryx` supplies the components, `hairline-create` draws illustrations, 21st gives layout ideas and `unslop` does the final review. `ponytail` applies to all code. Where a skill conflicts with this file, this file wins.

## Code rules

- Work object-oriented. Behaviour belongs to a class with one clear responsibility, and is shared through base classes or composition, not loose functions that pass data around. Pytest tests and fixtures stay plain functions.
- One class per file, named after it. Only `types/` and `resources/` group small data types and enums by subject, and an exception may stay with the class that raises it. When tests need several classes of one kind, add a manager that constructs them, as `Verify` does. Unit tests check this.
- Type everything; mypy runs in strict mode. Public functions and classes have docstrings.
- Structure data and objects as standard `@dataclass` classes: settings, API data, test data, page objects and components. Data is `frozen=True, slots=True, kw_only=True`. Pydantic only checks data from outside, through `TypeAdapter` or `Verify.response`; Ruff rejects `BaseModel`. Exceptions: enums, exceptions, protocols and classes a library makes us extend.
- Dataclasses and other types live in the `types/` folder of their package, one subject per file: `src/shared/types`, `src/backend/types` (API data), `utilities/types`, `scripts/types`, `resources/types` (test data). Page objects and components have their own folders instead. A unit test checks this.
- No hardcoded strings in code or tests. Messages go in `resources/messages.py`, shared names (options, markers, files, sites) in `resources/names.py`, test data in `resources/test_data/`, longer data in YAML there. Locators are named fields of their page object. Literals are fine only in docstrings, one-off syntax such as Git arguments, and pytest `parametrize` names.
- Keep the root clean. Everything for Test Runner, including Docker files, its web packages and deployment settings, goes inside `test_runner/`. Add a file to the root only when a tool requires it there. Tool caches go in `.cache/`.
- Files: aim for 500 lines, 700 at most. Functions: 50 lines at most.
- Prefer the smallest change that works, but never drop types, tests, security or accessibility to get there.
- Secrets come only from environment variables. Add each new key to `.env.example`.

## Test rules

- **This project follows the Page Object Model, everywhere.** Every file belongs to a page and is named after it, in every folder and not only in `pages/`: `home_page.py`, `test_home_page.py`, test data, types, requirements and test plans. Split by page, not by feature or technique. Only code that serves every page, such as settings, verifications and base classes, is named by what it does. A unit test checks the names.
- Page objects are in `src/frontend/pages/<site>`, shared widgets in `components`. Each API resource is a page too, in `src/backend/pages/<site>`, with its data types in `src/backend/types/<site>`. Tests decide what to check, always through `Verify`.
- No raw `assert` and no Playwright `expect`, in any test including unit tests; Ruff rejects both. Import only `Verify` from `utilities/verifications/verify.py`: `Verify.element` and `Verify.page` for the browser, which wait and retry, and otherwise `Verify.value`, `Verify.items`, `Verify.response`, `Verify.request` or `Verify.softly`. When a check is missing, add a method to the verifier behind it. Name what is checked with `Check` in `resources/messages.py`. `pytest.raises` is fine for expected errors.
- `utilities/` holds helpers any test can use, such as verifications. **Only `utilities/integrations/` may import an outside tool** such as Playwright or Allure, and Ruff rejects it elsewhere. Everything else uses our classes there: `ApiClient`, `BrowserPage`, `Element`, `BrowserNetwork`, `AxeScanner`, `LoadRunner`, `LoadUser`, `PostgresDatabase` and `AllureReport`. When a class lacks something, add a small method to it. Each tool has its own folder, such as `playwright_utils`, whose files start with the tool's name. Add a new tool to the banned list in `pyproject.toml`. pytest, Pydantic and PyYAML are not restricted. FastAPI is used directly, but only in `test_runner/server`, because it is that server's framework. Tests and load scenarios stay in `tests/`.
- Attach data to reports only through `utilities/integrations/allure_utils/allure_report.py`, which hides secrets.
- Reports are public. `Verify.response` hides secrets in its messages, but `Verify.element`, `Verify.value`, `Verify.items` and `Verify.softly` print what they compare, so never give them passwords, tokens or one-time codes. Give secret fields of a dataclass `field(repr=False)`, and keep them out of step names. Playwright traces hold passwords and tokens too, so never upload or publish them.
- Use role or test-id locators and the auto-waiting `Verify.element`. No sleeps.
- Every test creates its own data and passes alone, in any order and in parallel.
- Never change the seeded Toolshop accounts, and never use them for failed-login tests.
- Mark a test `prod_safe` only if it creates no accounts, orders or messages and changes nothing others can see. A guest cart is fine. Mark it `requires_feature` when an environment may lack the feature.
- Every test of a site has one `@pytest.mark.testcase("TC-0001")` ID, unique in the project and never reused. Take it from the test plan, which uses the next free number. A unit test checks this; unit tests themselves have no ID. Once the Test Runner website exists, it gives out the IDs.
- Every test plan covers each kind of case in the `plan-tests` skill, including edge cases, failures and security, or says why not.
- When a test hits a real bug of the site, keep the correct check and wrap only that check in `KnownDefect` from `utilities/known_defect.py`. The bug first needs an ID and steps under Known defects in `documents/srs`, and an entry in `Defect`. The test fails when the bug is gone.
- Never weaken an assertion to make a test pass. Staging has bugs on purpose, so failures there can be correct.

## Safety limits

- Test Runner is public: follow "Security of Test Runner" in the plan, and give every new endpoint tests for access, hostile input and size limits. Database tests and local sign-in work only with a local database.
- Load tests, contract fuzzing and admin changes run only on `preprod`, a private copy. Never on the public sites. Mark a load test `load`: code refuses it anywhere else.
- Tests that send attack-style input are marked `intrusive`. Code skips them everywhere except on a private copy; never work around that.
- Toolshop's licence forbids hosting it publicly. Keep its ports bound to `127.0.0.1`.
