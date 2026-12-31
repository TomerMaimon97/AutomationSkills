# AutomationSkills

Python Playwright showcase that tests Toolshop (UI and API) and SauceDemo (UI). Test Runner, in `test_runner/`, is our website for test cases, bugs and results.

@STATUS.md

## Following the status

- `STATUS.md` says what is done and what comes next. The first long plan is only in Git history, as `documents/plans/2026-12-28-automation-showcase.md`.
- Work on the steps in `STATUS.md`, in order. All work happens on `main`, at the owner's request: no feature branches or pull requests for now. Push only after the checks pass, and pull first, because other sessions may push too.
- A step is done only when its checks have been run and pass. Record what was run; never tick an item on assumption.
- Update `STATUS.md` in the same commit as the work, so GitHub always shows real progress.
- Ask the owner before a change that affects scope, cost, security, public behaviour or a choice they made, and record it under "Decisions".
- New ideas go under "Ideas for later", not into the current step.
- Never run `git stash -u` or `git clean` here: both delete the owner's empty or untracked folders. Commit first, then switch branches.
- Never start a GitHub pipeline, and never add a trigger to one: the minutes are for the owner's other projects. `ci.yml` starts only by hand, by the owner. The checks before a push therefore run on this computer.
- Commit and push after each finished piece of work. Never commit secrets; the repository is public.

## Commands

- Set up: `uv sync`, `uv run pre-commit install`, then `uv run python -m src.scripts.install_skills`
- All checks: `uv run pre-commit run --all-files`
- Unit tests: `uv run pytest tests/unit`
- Choose a target: `uv run pytest --site toolshop --env staging`
- Choose tests: `--suite smoke`, as in `config/suites.yaml`, or `--testcase TC-0002`, instead of folders. `--retries 1` repeats a failed test; use it only when asked, because it can hide unstable tests.
- Show the log while tests run: `uv run pytest --log-cli-level=INFO`. For a failed test pytest shows it anyway.
- Load test, preprod only: `uv run pytest --suite load --env preprod`. Change it with `--users`, `--spawn-rate` and `--run-time`; the usual load and the limits are in `config/sites/toolshop/preprod.yaml`.
- Database tests: `docker compose -f test_runner/docker/database/compose.yaml up -d --wait`, set `DATABASE_URL` as `.env.example` shows, then `uv run python -m src.scripts.update_database` and `uv run pytest tests/unit`. Without it they are skipped.
- Test Runner on this computer: with the same database, `uv run python -m src.scripts.import_records`, then `uv run python -m test_runner.server.local`. The chat of the detective offers the AI only with `OPENROUTER_KEY`, and its bot always: `uv run --env-file .env python -m test_runner.server.local`.
- MCP server for AI agents, in `test_runner/mcp`: it exists but is not switched on, so never add it to an agent's settings or put it online unless the owner asks. An agent would start it with `uv run python -m test_runner.mcp.local` and a local `DATABASE_URL`. It can read everything and add cases and bugs, and nothing else.
- Website, in `test_runner/web`: `npm ci` and `npm run build`, which the local server then shows. After an API change, `uv run python -m src.scripts.export_api .cache/openapi.json` and `npm run types`. After a theme change, `npm run theme`.
- Texts of the website: only in `test_runner/web/src/language`, one file per area. Add a text to `en/<area>.ts` and `he/<area>.ts` under the same name, and read it with `useLanguage()`; helpers outside React receive the texts. `npm run build` stops at a missing translation, and at a text written elsewhere. For another language, add a folder, a flag and an entry in `languages.ts`. The Hebrew CV is printed from `test_runner/web/cv`, as its first lines explain.
- Tests of Test Runner itself: they leave data behind, so they use a copy with a throwaway database. With `DATABASE_URL` on port 5433, run `src.scripts.update_database`, `src.scripts.import_records` and `uv run python -m test_runner.server.local 8001`, then `uv run pytest tests/ui tests/api tests/accessibility --site test_runner --env preprod -n 2`. Never point them at port 8000, the owner's copy, and start the throwaway one without `OPENROUTER_KEY`: tests make up the AI's answers and never ask a real one.
- Report: add `--alluredir artifacts/allure-results --clean-alluredir`, then `npx allure@3.34.1 awesome --single-file -o artifacts/report artifacts/allure-results`
- Upload a run: run tests with the same `--alluredir`, then `uv run python -m src.scripts.upload_run`, which sends it to the local site. `RunReader` leaves out secrets, local folders, traces and screenshots; keep it that way. For the site online, give its address, and set `UPLOAD_TOKEN`.
- Online: https://automation-test-runner.vercel.app, the Vercel project `automation-test-runner`. A push does not deploy it. From a clean copy of `main`: `vercel link --yes --project automation-test-runner`, then `vercel deploy --prod`. Undo with `vercel rollback <previous address>`. Apply table changes first, with `src.scripts.update_database` as the user `postgres`.

## Test cases and bugs

Test Runner's database is the only place for them. `resources/starting_data.yaml` is its copy in Git: a new database starts from it, and unit tests check IDs against it. The website shows only what is stored, so there are no separate requirements. The website's test plans are groups of cases, chosen by the rules in `test_runner/web/src/kinds/plans.ts`. A requirement is its ID, such as `HOME-01`, on the cases and bugs that need it, with its text in the case's description.

1. Start the database and Test Runner on this computer, as under Commands.
2. Find what exists: `curl -s "http://localhost:8000/api/cases?site=toolshop&page_name=home"`, and the same for `/api/bugs`. It answers in pages of 50; add `&page=2`.
3. Create a case or bug by sending JSON with the fields of `CaseContent` or `BugContent` in `test_runner/server/types`. The answer holds the new ID.

```bash
TOKEN=$(curl -s -X POST http://localhost:8000/api/local-sign-in | python -c "import json,sys; print(json.load(sys.stdin)['token'])")
curl -s -X POST http://localhost:8000/api/cases -H "Authorization: Bearer $TOKEN" -H "Content-Type: application/json" -d @case.json
```

4. To change one, `PUT` `{"version": <current version>, "content": {...}}` to `/api/cases/<ID>`. Archive with `"archived": true`; nothing is deleted.
5. Run `uv run python -m src.scripts.export_records`, and commit the file with the work.

## Skills and agents

| Step | Skill | Agent |
|---|---|---|
| Number the requirements | `/analyze-srs` | `srs-analyst` |
| Plan the tests | `/plan-tests` | `test-planner` |
| Write the tests | `/write-tests` | `api-test-developer`, `frontend-test-developer`, `performance-tester` |
| Review them | none | `test-reviewer` |
| Run them | `/run-suite` | none |
| Explain failures | `/triage-failures` | `failure-triager` |

These are ours and are kept in Git. Third-party skills are in `.claude/skills/outsource`, ignored by Git and restored with `uv run python -m src.scripts.install_skills`; their commands start with `/outsource:`. For the Test Runner website, `hallmark` sets the direction, `astryx` supplies the components, `hairline-create` draws illustrations, 21st gives layout ideas and `unslop` does the final review. `ponytail` applies to all code. Where a skill conflicts with this file, this file wins.

## Code rules

- Work object-oriented. Behaviour belongs to a class with one clear responsibility, and is shared through base classes or composition, not loose functions that pass data around. Pytest tests and fixtures stay plain functions.
- Functions receive values and objects, never other functions: no `lambda`, `partial` or `Callable` parameter. When behaviour must vary, pass an object with a method, as `DatabaseSource`, or let the caller act inside a `with` block. Only where a library demands a function, such as Playwright's routes, FastAPI's dependencies or MCP tools, may one be passed. A unit test checks this.
- One class per file, named after it. Only `types/` and `resources/` group small data types and enums by subject, and an exception may stay with the class that raises it. When tests need several classes of one kind, add a manager that constructs them, as `Verify` does. Unit tests check this.
- Type everything; mypy runs in strict mode. Public functions and classes have docstrings.
- Structure data and objects as standard `@dataclass` classes: settings, API data, test data, page objects and components. Data is `frozen=True, slots=True, kw_only=True`. Pydantic only checks data from outside, through `TypeAdapter` or `Verify.response`; Ruff rejects `BaseModel`. Exceptions: enums, exceptions, protocols and classes a library makes us extend.
- Dataclasses and other types live in the `types/` folder of their package, one subject per file: `src/shared/types`, `src/backend/types` (API data), `utilities/types`, `src/scripts/types`, `resources/types` (test data). Page objects and components have their own folders instead. A unit test checks this.
- No hardcoded strings in code or tests. Messages go in `resources/messages.py`, shared names (options, markers, files, sites) in `resources/names.py`, test data in `resources/test_data/`, longer data in YAML there. A table that gives a site test its rows is a CSV file beside the test data of its page, such as `payment_page_cases.csv`, read with `PandasTable`. A blank cell means the default or `None`, and `<empty>` an empty text. Never write a password in one: name its kind, or how to make it. Switches, enum members and data of unit tests stay in Python. Locators are named fields of their page object. Literals are fine only in docstrings, one-off syntax such as Git arguments, and pytest `parametrize` names.
- Keep the root clean. Everything for Test Runner, including Docker files, its web packages and deployment settings, goes inside `test_runner/`. Add a file to the root only when a tool requires it there. Tool caches go in `.cache/`.
- Files: aim for 500 lines, 700 at most. Functions: 50 lines at most.
- Prefer the smallest change that works, but never drop types, tests, security or accessibility to get there.
- Secrets come only from environment variables. Add each new key to `.env.example`.

## Test rules

- **This project follows the Page Object Model, everywhere.** Every file belongs to a page and is named after it, in every folder and not only in `pages/`: `home_page.py`, `test_home_page.py`, test data and types. Split by page, not by feature or technique. Only code that serves every page, such as settings, verifications and base classes, is named by what it does, and the manager of a site's pages is named after the site, as `src/pages/toolshop/toolshop_manager.py`. A unit test checks the names.
- Page objects are in `src/pages/<site>`, shared widgets in `components`. Each API resource is a page too, in `src/backend/pages/<site>`, with its data types in `src/backend/types/<site>`. Load scenarios are in `src/pages/load/<site>`. Tests decide what to check, always through `Verify`.
- **One manager per site.** A test takes its site's manager, plus only the data it needs, such as `account` or `guest`: the fixtures `sauce`, `toolshop` and `runner`. `ui` holds the pages, `api` the API pages, and `network` and `environment` the rest, as in `toolshop.ui.login.open()`. The Toolshop also has `carts`, `catalog`, `shown_list` and `checkout`. Never ask for a part as a fixture of its own, such as `network`; a unit test checks this. The managers are in `tests/fixtures`, and set up each part when it is first used, so API tests open no browser. Add each new page to the manager beside it, `src/pages/<site>/<site>_manager.py` or `src/backend/pages/<site>/<site>_manager.py`. Only `axe_scanner` and `load_runner` stay fixtures. The Toolshop checkout has a guard that stops real orders: only its `checkout_page` fixture may construct it, and tests reach it as `toolshop.checkout`.
- No raw `assert` and no Playwright `expect`, in any test including unit tests; Ruff rejects both. Import only `Verify` from `utilities/verifications/verify.py`: `Verify.element` and `Verify.page` for the browser, which wait and retry, and otherwise `Verify.value`, `Verify.items`, `Verify.response`, `Verify.request` or `Verify.softly`. When a check is missing, add a method to the verifier behind it. Name what is checked with `Check` in `resources/messages.py`. `pytest.raises` is fine for expected errors.
- `utilities/` holds helpers any test can use, such as verifications. What handles secrets, one-time codes or login tokens is in `utilities/security`. **Only `utilities/integrations/` may import an outside tool** such as Playwright or Allure, and Ruff rejects it elsewhere. Everything else uses our classes there: `ApiClient`, `BrowserPage`, `Element`, `BrowserNetwork`, `AxeScanner`, `LoadRunner`, `LoadUser`, `PostgresDatabase`, `McpServer`, `PandasTable` and `AllureReport`. When a class lacks something, add a small method to it. Each tool has its own folder, such as `playwright_utils`, whose files start with the tool's name. Add a new tool to the banned list in `pyproject.toml`. pytest, Pydantic and PyYAML are not restricted. FastAPI is used directly, but only in `test_runner/server`, because it is that server's framework. `tests/` holds only tests and their fixtures, and a unit test checks this. Flows, such as page objects and load scenarios, are in `src/`.
- Attach data to reports only through `utilities/integrations/allure_utils/allure_report.py`, which hides secrets.
- Log only through `Logger` from `utilities/logger.py`; Ruff rejects `logging`. Reports include the log and are public, so never log request bodies, headers, query texts, visitors' addresses or tracebacks. Steps, API requests and server requests are logged already.
- Reports are public. `Verify.response` hides secrets in its messages, but `Verify.element`, `Verify.value`, `Verify.items` and `Verify.softly` print what they compare, so never give them passwords, tokens or one-time codes. Give secret fields of a dataclass `field(repr=False)`, and keep them out of step names. Playwright traces hold passwords and tokens too, so never upload or publish them.
- Use role or test-id locators and the auto-waiting `Verify.element`. No sleeps.
- Every test creates its own data and passes alone, in any order and in parallel.
- Never change the seeded Toolshop accounts, and never use them for failed-login tests.
- Mark a test `prod_safe` only if it creates no accounts, orders or messages and changes nothing others can see. A guest cart is fine. Use `requires_feature` only for features that an environment where the test may run lacks, such as `carts` on staging.
- Every test of a site has one `@pytest.mark.testcase("TC-0001")` ID, unique in the project and never reused. Test Runner gives out the IDs: create the case there first, then export. Unit tests check this, and that the starting data has the case; unit tests themselves have no ID. Requirement IDs belong on the case, not on the test.
- Every test reads from top to bottom, as `tests/accessibility/test_runner/test_bug_list_page.py` does: short blocks with a blank line between them, each doing something and then checking it, without `if` or `else` where a page object, fixture or test data can hold the difference. For every item of a list, collect the values and use `all_equal`, `all_in` or `all_match` of `Verify.items`.
- Every test has a docstring in simple English; Ruff checks that it exists. One line says what the test proves, without repeating its name. A site test with several steps adds a `Flow:` of one or two lines. Comments mark the parts of a long test and give reasons that the code does not show, such as a mock, a wait or a known bug, and never repeat the code.
- Use as few marks as possible: only those that select tests, protect a site or do work. A file of Test Runner tests sets `pytestmark = pytest.mark.private_only` once. Never set `prod_safe` for a whole file.
- The cases of a page cover each kind of case in the `plan-tests` skill, including edge cases, failures and security, or says why not.
- When a test hits a real bug of the site, keep the correct check and wrap only that check in `KnownDefect` from `utilities/known_defect.py`. The bug first needs a record in Test Runner with steps to reproduce it, and an entry in `Defect`. The test fails when the bug is gone.
- Never weaken an assertion to make a test pass. Staging has bugs on purpose, so failures there can be correct.

## Safety limits

- Test Runner is public: keep every protection in "Security of Test Runner" below, and give every new endpoint tests for access, hostile input and size limits. Database tests and local sign-in work only with a local database.
- Load tests, contract fuzzing and admin changes run only on `preprod`, a private copy. Never on the public sites. Mark a load test `load`: code refuses it anywhere else.
- Tests that send attack-style input are marked `intrusive`. Code skips them everywhere except on a private copy; never work around that.
- Toolshop's licence forbids hosting it publicly. Keep its ports bound to `127.0.0.1`.

## Security of Test Runner

Each protection has a test or a release check. Nothing is released while one fails.

- **Writing:** there are no accounts. Visitors can try every action on test cases, bugs and test plans, but at the owner's request their changes stay in the local storage of their browser, in `test_runner/web/src/api/visitorChanges.ts`, and are never sent. The same holds for the website on the owner's computer. The server accepts changes only with the owner's token, which online does not exist. Every stored version stays in the history, and nothing stored can be deleted. `UPLOAD_TOKEN` can add runs and nothing else. A wrong token is refused. Tokens travel in a header, never a cookie, and are compared in constant time.
- **Injection:** queries are fixed text and values travel separately. The site shows text as text, under a strict content security policy.
- **Database user:** the server connects as `test_runner_server`, which cannot delete records or change history or tables. Tests run with its rights. A new table needs its grant and policy in `schema.py`.
- **Overload:** requests per address, request size, text length, page size and query time are capped. Public answers are cached.
- **Leaks:** errors never show queries, addresses or tokens. The log holds only the method, path, status and duration of a request, on one line, and the cause of a failure. API documentation pages are off. Browser keys cannot reach the tables.
- **AI:** 10 questions a day per visitor and 50 for the site, counted in the database. The server chooses what is sent, and only data that the site already shows. The AI has no tools, and its answer is shown as text. Visitors' addresses are kept only as keyed hashes.
- **MCP server:** not switched on. It opens no port, accepts only a local database, and cannot change, archive or delete a record.
- **Local sign-in:** a separate start file that accepts only this computer and a local database. It makes a new random owner token at every start, which `/api/local-sign-in` gives to programs on this computer.
- **Before a release:** scans of dependencies and code, `/security-review`, a smoke test and a rollback that has been tried.
