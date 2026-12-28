# Status

Plan: `documents/plans/2026-12-28-automation-showcase.md`. **Current phase: 1.**

| Phase | State |
|---|---|
| 1. Foundation | Ready to merge, [PR #1](https://github.com/TomerMaimon97/AutomationSkills/pull/1) |
| 2. Early risk checks: private Toolshop, OpenAPI 3.2 | Not started |
| 3. Thin slice: one API, UI and network test with Allure | Not started |
| 4. Agents, skills and SRS | Not started |
| 5. Full test coverage | Not started |
| 6. Executor server and runner | Not started |
| 7. Executor website | Not started |
| 8. Deployment | Not started |

## Phase 1 checklist

- [x] Git ignore rules, plan and pull request
- [x] Typed settings for sites, environments and suites
- [x] Guards: unavailable environments, missing features and `prod_safe`
- [x] Strict typing, lint and length checks
- [x] Project guidelines and VS Code settings
- [x] All pre-commit hooks pass
- [x] CI is green on GitHub (Linux and Windows)

## Changes from the plan

- **Design skills move to phase 7.** Only the website needs them. Ponytail is included now, without its hooks, because they read session logs.
- **Skills are copied into the repo, not installed as plugins.** Pinning a plugin source to an exact commit needs a newer Claude Code version.
- **New `private` availability label**, so preprod is not described as either existing publicly or missing.

## Ideas for later

None yet.
