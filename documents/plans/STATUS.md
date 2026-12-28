# Status

Plan: `documents/plans/2026-12-28-automation-showcase.md`. **Current phases: 5 (tests) and 6, slice 1 (Test Runner), side by side.**

| Phase | State |
|---|---|
| 1. Foundation | Merged, [PR #1](https://github.com/TomerMaimon97/AutomationSkills/pull/1) |
| 2. Early risk checks: private Toolshop, OpenAPI 3.2 | Merged, [PR #3](https://github.com/TomerMaimon97/AutomationSkills/pull/3) |
| 3. Thin slice: one API, UI and network test with Allure | Done, [PR #6](https://github.com/TomerMaimon97/AutomationSkills/pull/6) |
| 4. Agents, skills and SRS | Done. Agents and skills merged in [PR #2](https://github.com/TomerMaimon97/AutomationSkills/pull/2); requirements for all 15 pages; Login went through planning, writing and review |
| 5. Full test coverage | Started: the Toolshop cart and checkout come first |
| 6. Test Runner, in slices | Slice 1, test cases and bugs, in progress: the server is built, the website is next |
| 7. Finish the website | Not started |
| 8. Deployment | Not started |

## Phase 1 checklist

- [x] Git ignore rules, plan and pull request
- [x] Typed settings for sites, environments and suites
- [x] Guards: unavailable environments, missing features and `prod_safe`
- [x] Strict typing, lint and length checks
- [x] Project guidelines and VS Code settings
- [x] All pre-commit hooks pass
- [x] CI is green on GitHub (Linux and Windows)

## Phase 2 checklist

- [x] Schemathesis reads the OpenAPI 3.2 spec directly: all 88 operations, no conversion needed
- [x] A private Toolshop runs in Docker with starting data, on `127.0.0.1` only
- [x] A browser on the host can use it: shop, search and API calls work
- [x] A browser in a container can use it, sharing the gateway container's network

## Phase 3 checklist

- [x] One API, one UI and one network test, with requirement IDs and a test plan
- [x] They pass in parallel on preprod, prod and staging
- [x] Each one fails when the behaviour it checks is broken
- [x] A run on one site never collects the other site's tests
- [x] Allure 3 builds a single-file report
- [x] The same tests pass on GitHub against the private Toolshop
- [x] Independent review of the tests; both findings fixed, and a real shop defect recorded
- [x] Search tests cover edge, negative, failure and security cases
- [x] Code keeps attack-style tests off public sites, and accepts only a local address as private

## Phase 4 checklist

- [x] Seven agents and five skills
- [x] Numbered requirements for 11 Toolshop pages and 4 SauceDemo pages, with known defects
- [x] Login taken through our agents: a plan, 16 API and UI tests, two of them with mocked traffic, and two independent reviews
- [x] All review findings fixed, including passwords and tokens that could reach a report
- [x] Three Login tests report known defects of the shop: LOGIN-DEFECT-01, 02 and 04

## Phase 5 checklist

- [x] Admin tests cannot run on public sites
- [x] Test plans for SauceDemo and for these Toolshop pages: register, account, contact, cart, checkout and admin
- [ ] Test plans for the Toolshop home, category, product and rentals pages
- [ ] Cart and checkout tests, with two purchases from start to finish, reviewed
- [ ] Register, account and contact tests, reviewed
- [ ] Home, category, product and rentals tests, reviewed
- [ ] Admin and SauceDemo tests, reviewed
- [ ] Contract tests against the API specification
- [ ] More load tests and accessibility checks
- [ ] Smoke tests in Firefox and WebKit

## Phase 6, slice 1 checklist: test cases and bugs

- [x] Database tables, and rules for creating, editing, conflicts, archiving and undoing
- [x] API, with writing only for the owner
- [ ] Protections listed under "Security of Test Runner" in the plan, each with a test
- [x] Existing test cases and known defects can be imported from the documents
- [ ] Website: list, detail, editing and history, for test cases and bugs
- [ ] Browser, API and accessibility tests of the website, reviewed
- [ ] CI: website checks, dependency scan and static security scan
- [ ] Deployed to Vercel and Supabase, with a smoke test and a tried rollback

## Release gates still to build

Details are in the plan under "Release gates".

- [ ] Phase 6: dependency and static security scans in CI; tests for access, pairing codes, hostile uploads and test case tokens
- [ ] Phase 7: access and hostile-report tests against the website
- [ ] Phase 8: image scan, security headers, `/security-review`, smoke test after release and a tried rollback

## Changes from the plan

- **Our agents and skills come before phase 3**, at the owner's request. They get another trial once real tests exist to copy from.
- **Ponytail is included without its hooks**, because they read session logs.
- **21st needs no API key.** It signs in through the browser, and we use its read-only address.
- **The worker limit is enforced in code.** A trial showed that only a skill's wording held it.
- **Third-party skills are installed locally and ignored by Git**, at the owner's request. A script restores the reviewed versions.
- **New `private` availability label**, so preprod is not described as either existing publicly or missing.
- **The project is structured with dataclasses**, at the owner's request. Pydantic only validates outside data, such as YAML and API responses.
- **The owner's folder layout is used as it is**: `src/backend`, `src/frontend`, `src/shared` and `utilities`, with no `src/automation` wrapper. `utilities` holds integrations such as Allure, and verification methods.
- **All Test Runner content lives in `test_runner/`**, including the Docker files, at the owner's request, to keep the root clean. For the same reason, `CLAUDE.md` is in `.claude/`, tool caches share `.cache/`, and the Python version is set only in `pyproject.toml`.
- **Dataclasses live in `types/` folders**, one per package, at the owner's request. A unit test checks it.
- **The Page Object Model applies everywhere**, at the owner's request. Every file is named after its page, including API code, tests, test data and requirements. `src/backend` therefore has `pages` instead of clients.
- **GitHub runs the smoke tests against the private Toolshop**, not the live site, so checks don't depend on someone else's server.
- **Connections to outside tools live in `utilities/integrations/`**, one folder per tool, such as `playwright_utils`, at the owner's request. Nothing else may import a tool: pages, tests and fixtures use our own classes, which hide it. Ruff checks this.
- **Work happens directly on `main`** from phase 3 on, at the owner's request, instead of one branch and pull request per phase.
- **Behaviour lives in classes**, at the owner's request: `Settings`, `RunPolicy`, `Verify`, `AllureReport` and `BrowserNetwork`. Tests, fixtures and pytest hooks stay functions.
- **Every test plan covers a fixed list of case kinds**, including edge cases and security, at the owner's request. Phase 3 therefore has more than three tests, so later pages have a full example to copy.
- **New `intrusive` marker and `security` suite.** `prod_safe` protected only prod, so nothing kept attack-style tests off the public staging site.
- **Text lives in `resources/`**, at the owner's request: messages, shared names, test data and the list of outsourced skills. Code and tests refer to it instead of repeating strings.
- **The website is called Test Runner and also manages test cases**, at the owner's request, to replace paid tools such as Tuskr. Claude edits them through MCP. It is built in phases 6 and 7; the plan has the details.
- **Every test of a site has a test case ID**, at the owner's request, through the `testcase` marker. A unit test checks that each has one and that none repeats.
- **Page elements are checked with `Verify.element`**, at the owner's request, instead of calling Playwright's `expect` in tests. It still waits and retries, because `Element` uses `expect` inside.
- **No separate network level**, at the owner's request. Tests that mock or capture browser traffic are in `tests/ui`; tests that call the API directly are in `tests/api`. The `network` suite is gone too.
- **axe, Locust and the database connection came forward from phase 5 and 6**, at the owner's request, each with one test that proves it works. Broader coverage and the database tables stay in their phases.
- **Load tests are pytest tests that start Locust in its own process.** They therefore have test case IDs, the same guards and a place in the report. They do not run on GitHub, whose shared machines give meaningless times.
- **The executor is now called Test Runner everywhere**, at the owner's request, so its folder is `test_runner/`.
- **Supabase and Vercel replace Neon, Firebase and Cloudflare**, at the owner's request. The plan lists the effects under "Free services".
- **Test Runner starts before phases 4 and 5 are finished**, at the owner's request, and phases 6 and 7 are built in slices, server and website together, so each slice is usable.
- **Test Runner has a bug tracker**, at the owner's request, in the first slice. Bugs and test cases share one storage class and one table.
- **Archiving and undoing are ordinary updates**, and the content of a record is stored as one JSON value, checked on the way in and out. This leaves fewer addresses to attack and less code.
- **Every class has its own file, and tests check everything through `Verify`**, at the owner's request. It constructs the verifiers in `utilities/verifications/`, so a test imports one class instead of several. Types and names stay grouped by subject. Unit tests check both rules.
- **Tests that hit a real bug of a site are marked as known defects**, at the owner's request. They keep checking the correct behaviour, are reported as expected failures with the defect's ID, and fail once the bug is gone.
- **New `private_only` marker.** Nothing kept tests that sign in as an admin or place orders off the public staging site, so code now skips them everywhere except on a private copy. It also covers defects confirmed only there.

## Open points

- Phase 5: add a UI test with mocked responses for HOME-DEFECT-01 in `documents/srs/toolshop/home.md`.
- Phase 6, slice 4: decide where live run progress is kept, because Vercel's server memory is not shared.
- Phase 6, slice 5: confirm Tuskr's price on its own page before showing it, and recheck the other prices.

## Ideas for later

None yet.
