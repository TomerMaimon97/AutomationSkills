---
name: write-tests
description: Use when adding or changing automated tests, page objects, API pages or fixtures in this repository, or when turning test cases into code.
argument-hint: "<site>/<area> or test name"
---

# Write tests

Follow the test and code rules in `.claude/CLAUDE.md`. This skill adds the working steps.

1. Read the page's cases and bugs in Test Runner, as "Test cases and bugs" in `.claude/CLAUDE.md` shows. If there are none, use plan-tests first.
2. Read `tests/accessibility/test_runner/test_bug_list_page.py`, the example of how a test should read, and the nearest existing test, page object or API page. Match their style. Reuse fixtures from `tests/fixtures`.
3. Decide which page the test belongs to. Every file is named after its page: `home_page.py`, `test_home_page.py`.
4. Look at the real thing before writing: the page's roles and `data-test` attributes, or the API's actual response. Never guess a locator or a field name.
5. Put code where it belongs:

| Code | Place |
|---|---|
| Locators and page actions | `src/pages/<site>/<page>_page.py`, shared widgets in `components` |
| Managers of the pages of a site | `src/pages/<site>/<site>_manager.py`, `src/backend/pages/<site>/<site>_manager.py`; add each new page there |
| The one manager that a test takes | `tests/fixtures/<site>_manager.py`, as in `toolshop.ui`, `toolshop.api`, `toolshop.network` |
| API calls and response types | `src/backend/pages/<site>/<page>_page.py`, `src/backend/types/<site>/<page>_page.py` |
| Load scenarios | `src/pages/load/<site>/<page>_page.py`, with the path in `Scenario` in `resources/names.py` |
| Tests | `tests/<level>/<site>/test_<page>_page.py` |
| Setup and clean-up | `tests/fixtures` |
| Reusable checks | A method of the verifier in `utilities/verifications/`, called through `Verify` |
| Report steps and attachments | `AllureReport` in `utilities/integrations/allure_utils/allure_report.py` |
| Anything that calls an outside tool, such as Playwright | A method of our class in `utilities/integrations/`, never an import elsewhere |
| Messages, names and test data | `resources/messages.py`, `names.py`, `test_data/<site>/<page>_page.py` |
| Rows for a test that runs once per row | A CSV file beside that test data, `<page>_page_<table>.csv`, read with `PandasTable` |
| What is expected | The test itself, using values from `resources` |

6. Add `@pytest.mark.testcase("<TC ID>")` with the ID from Test Runner, plus only the marks it needs: `smoke`, `prod_safe`, `security`, `intrusive` or `private_only` as the case says, and `requires_feature` for a feature that an environment where it may run lacks. Requirement IDs stay on the case.
7. Describe the test in its docstring, and comment its flow where the reason is not visible, as "Test rules" in `.claude/CLAUDE.md` says.
8. Prove the test can fail: change the expected value, see it fail for the right reason, then restore it.
9. Run it alone, then with `-n 2`, on an environment the case allows. Then run `uv run pre-commit run --all-files`.

A security test asserts the safe result, such as "no products" or "403", not only that nothing crashed. For access rules, also check that the refused action changed nothing.

If the site contradicts the requirement, keep the correct check and report a product bug. Create the bug in Test Runner, export, add it to `Defect` in `resources/names.py`, then wrap only the failing check in `KnownDefect`. Do every other step and check outside it, so that it hides nothing else. If the requirement looks wrong, report that instead of choosing a side.

Finish by listing the tests added, their IDs, and the exact commands run with their results.
