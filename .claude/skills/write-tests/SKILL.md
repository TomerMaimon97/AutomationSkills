---
name: write-tests
description: Use when adding or changing automated tests, page objects, API clients or fixtures in this repository, or when turning a test plan into code.
argument-hint: "<site>/<area> or test name"
---

# Write tests

Follow the test and code rules in `.claude/CLAUDE.md`. This skill adds the working steps.

1. Read the plan in `documents/plans/tests/<site>/<area>.md`. If there is none, use plan-tests first.
2. Read the nearest existing test, page object or client, and match its style. Reuse fixtures from `tests/fixtures`.
3. Look at the real thing before writing: the page's roles and `data-test` attributes, or the API's actual response. Never guess a locator or a field name.
4. Put code where it belongs:

| Code | Place |
|---|---|
| Locators and page actions | `src/frontend/pages`, shared widgets in `components` |
| API calls and response types | `src/backend/clients`, `src/backend/types` |
| Setup and clean-up | `tests/fixtures` |
| Reusable checks | `utilities/verifications.py` |
| Report attachments | `utilities/integrations/allure_report.py` |
| Connections to other outside tools | `utilities/integrations/`, one module per tool |
| Messages, names and test data | `resources/messages.py`, `names.py`, `test_data/` |
| What is expected | The test itself, using values from `resources` |

5. Add `@pytest.mark.requirement("<ID>")`, plus `smoke`, `prod_safe` and `requires_feature` as the plan says.
6. Prove the test can fail: change the expected value, see it fail for the right reason, then restore it.
7. Run it alone, then with `-n 2`, on an environment the plan allows. Then run `uv run pre-commit run --all-files`.

If the site contradicts the requirement, keep the correct assertion and report a product bug. If the requirement looks wrong, report that instead of choosing a side.

Finish by listing the tests added, their IDs, and the exact commands run with their results.
