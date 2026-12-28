---
name: plan-tests
description: Use when numbered requirements in documents/srs need a test plan, when deciding whether a check belongs in API, UI, end-to-end, accessibility or load tests, or when looking for coverage gaps.
argument-hint: "<site>/<area>"
---

# Plan tests

Turn `documents/srs/<site>/<area>.md` into `documents/test_plans/<site>/<area>.md`.

**First, check that the site has the feature.** Read `features` in `config/sites/<site>/*.yaml`. If no environment lists it, look for it in the API spec or on the site. If it is not there, stop and report that. Do not plan tests for something that cannot be tested.

## Choose the lowest level that can prove it

| What must be proved | Level | Folder |
|---|---|---|
| Rules, calculations, roles, validation, error codes | API | `tests/api` |
| Any valid or invalid request matches the published spec | Contract | `tests/contract` |
| What a user sees and can do on a page | UI | `tests/ui` |
| How the page copes with errors, slow or odd responses, using mocked traffic | UI | `tests/ui` |
| A main journey across the UI and API; keep these few | End-to-end | `tests/e2e` |
| WCAG checks of a page or state | Accessibility | `tests/accessibility` |
| Behaviour under many users | Load | `tests/stress` |

Test each rule once, at one level. A UI test covers how the result is shown, not the rule again. End-to-end journeys may pass through rules proved elsewhere.

## Cover every kind of case

Go through this list for each area. Plan each kind, or put it under Not planned with the reason, such as "the search needs no login".

| Kind | Ask |
|---|---|
| Happy path | Does the main use work, with the result read back? |
| Negative | Are invalid, missing and wrong-type inputs refused with the right error? |
| Edge | Empty, one, the maximum, just past it, Unicode, spaces, first and last page |
| State | Repeat, double submit, back button, expired session, two users at once |
| Security | Login and roles, another user's data, injection and scripts, data leaked in responses or errors, rate limits |
| Failure | Server error, timeout, slow or malformed response |
| Accessibility | WCAG checks, keyboard use |
| Compatibility | Firefox, WebKit and mobile size, for smoke tests |
| Performance | Limits under load, `preprod` only |

Pick cases by technique, not by guessing: one value per group that behaves the same, both sides of every limit, and a decision table when conditions combine. Put the effort where a failure would hurt most. A security case needs a requirement too; if there is none, ask for one.

## Rules

- Plan `Ready` requirements, and the clear parts of `Partly` ones. List the rest under Not planned with their question number.
- `prod_safe` is `yes` only if the test creates no accounts, orders or messages and changes nothing others can see. A guest cart is fine.
- Load tests, contract tests and any test that changes data as an admin are `preprod` only.
- A test that sends attack-style input to the server is `intrusive`, which code limits to a private copy. The same input in a mocked response never leaves the browser, so it may run anywhere.
- Mark as smoke only the one or two tests per area whose failure means the area is down.

## Output

1. A table with the columns `Test case | Test | Requirements | Kind | Level | Environments | prod_safe | Smoke | Expected result`. `Test` is the function name, starting with `test_`. `Test case` is its ID, such as `TC-0013`: the next number after the highest one in all of `documents/test_plans`. Never reuse or renumber an ID, even after a test is removed; list removed ones under Not planned.
2. `## Test data`: what each test creates and how. If there is no known way, say what is needed.
3. `## Not planned`: every requirement, or part of one, left out, with the reason.

Every ID in the requirements file, and every kind of case, appears in the table or under Not planned. Check this before finishing.
