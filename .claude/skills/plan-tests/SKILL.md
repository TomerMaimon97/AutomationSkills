---
name: plan-tests
description: Use when numbered requirements in documents/srs need a test plan, when deciding whether a check belongs in API, UI, network, end-to-end, accessibility or load tests, or when looking for coverage gaps.
argument-hint: "<site>/<area>"
---

# Plan tests

Turn `documents/srs/<site>/<area>.md` into `documents/plans/tests/<site>/<area>.md`.

**First, check that the site has the feature.** Read `features` in `config/sites/<site>/*.yaml`. If no environment lists it, look for it in the API spec or on the site. If it is not there, stop and report that. Do not plan tests for something that cannot be tested.

## Choose the lowest level that can prove it

| What must be proved | Level | Folder |
|---|---|---|
| Rules, calculations, roles, validation, error codes | API | `tests/api` |
| Any valid or invalid request matches the published spec | Contract | `tests/contract` |
| What a user sees and can do on a page | UI | `tests/ui` |
| How the page copes with errors, slow or odd responses | Network | `tests/network` |
| A main journey across the UI and API; keep these few | End-to-end | `tests/e2e` |
| WCAG checks of a page or state | Accessibility | `tests/accessibility` |
| Behaviour under many users | Load | `tests/stress` |

Test each rule once, at one level. A UI test covers how the result is shown, not the rule again. End-to-end journeys may pass through rules proved elsewhere.

## Rules

- Plan `Ready` requirements, and the clear parts of `Partly` ones. List the rest under Not planned with their question number.
- `prod_safe` is `yes` only if the test creates no accounts, orders or messages and changes nothing others can see. A guest cart is fine.
- Load tests, contract tests and any test that changes data as an admin are `preprod` only.
- Mark as smoke only the one or two tests per area whose failure means the area is down.

## Output

1. A table with the columns `Test | Requirements | Level | Environments | prod_safe | Smoke | Expected result`. `Test` is the function name, starting with `test_`.
2. `## Test data`: what each test creates and how. If there is no known way, say what is needed.
3. `## Not planned`: every requirement, or part of one, left out, with the reason.

Every ID in the requirements file appears in the table or under Not planned. Check this before finishing.
