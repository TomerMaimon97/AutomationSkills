---
name: plan-tests
description: Use when numbered requirements need test cases, when deciding whether a check belongs in API, UI, end-to-end, accessibility or load tests, or when looking for coverage gaps.
argument-hint: "<site>/<area>"
---

# Plan tests

Turn numbered requirements into test cases in Test Runner, as "Test cases and bugs" in `.claude/CLAUDE.md` shows.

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

1. Search Test Runner for the page's existing cases, so that none is repeated.
2. Create one case per test, with status `ready` once its expected results are clear and `draft` otherwise:

| Field | Content |
|---|---|
| `title` | What is proved, in plain words. The test function is named after it |
| `requirements`, `description` | The requirement IDs, and their text |
| `tags` | The kinds of case from the list above, plus `smoke` and `intrusive` where they apply |
| `level`, `environments` | Where it runs. Say `prod_safe` in the description when it is |
| `preconditions`, `test_data` | What the test creates and how. If there is no known way, say what is needed |
| `steps` | Each action with its expected result |
| `automation_plan` | `planned`, or `not_worth_it` with the reason in the description |

3. Export, and report a table of the new IDs, titles, levels and requirements.
4. Under `Not planned`, list every requirement, part of one or kind of case that was left out, with the reason.

Every requirement and every kind of case appears in the cases or under Not planned. Check this before finishing.
