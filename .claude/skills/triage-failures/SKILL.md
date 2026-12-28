---
name: triage-failures
description: Use when automated tests fail, are flaky or time out, when a run differs between environments, or when someone asks whether a failure is a real bug.
argument-hint: "[test name or results folder]"
---

# Triage failures

Give every failure one category, backed by evidence.

| Category | Evidence needed | Action |
|---|---|---|
| Product bug | The site breaks a requirement, the API spec, or its own request, such as a price filter returning prices outside the range | Leave the test red. Write a bug report |
| Test bug | The site is right and the test is wrong: old locator, wrong expected value | Fix the test |
| Flaky | The site was reached, and results are mixed on the same code and environment, with the race identified | Fix the cause. No reruns, sleeps or longer timeouts to hide it |
| Environment | The request never reached the site: DNS, connection refused, site down | Change nothing. Run again and record it |
| Unclear | None of the above is proved | Say what is missing |

## Steps

1. Read the error, trace and captured traffic before rerunning.
2. Rerun the failed test alone three times. Use the same environment.
3. Run it on another allowed environment to see whether the difference is the site or the test.
4. Check the expected value against the test case in Test Runner and the API spec. Change an expected value only when one of them supports it, and cite it. If no requirement exists, write "Requirement: none" in the report.
5. If you cannot rerun or edit, work from the evidence given and label the fixes as proposals.

## Output

A table with the columns `Test | Category | Evidence | Action`, then one bug report per product bug: title, environment, steps, expected with its requirement ID, actual, and the request or trace that shows it. End with the counts per category.

Put failed `security` tests first. For a site that belongs to someone else, do not commit or post how to exploit the problem; tell the owner of this repository, who decides how to report it.
