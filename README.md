# AutomationSkills

[![CI](https://github.com/TomerMaimon97/AutomationSkills/actions/workflows/ci.yml/badge.svg)](https://github.com/TomerMaimon97/AutomationSkills/actions/workflows/ci.yml)

A test automation showcase in Python and Playwright, covering UI, API, network, accessibility and load testing.

**Status:** the foundation is in place. The product tests and the website that runs them come next; see the [plan](documents/plans/2026-12-28-automation-showcase.md).

## What it tests

- **[Toolshop](https://practicesoftwaretesting.com)**: a demo tool shop with a web UI and a [documented REST API](https://api.practicesoftwaretesting.com/api/documentation). It is the main target because one product covers every kind of test here.
- **[SauceDemo](https://www.saucedemo.com)**: a widely used practice shop. It shows that the framework is not tied to one site.

| Environment | Toolshop | SauceDemo |
|---|---|---|
| `staging` | Stand-in: a hosted version with bugs on purpose | Not available |
| `preprod` | A private Docker copy, not public | Not available |
| `prod` | The live public site, safe tests only | The live public site, safe tests only |

## Set up

You need [uv](https://docs.astral.sh/uv/getting-started/installation/).

```bash
uv sync
uv run pre-commit install
uv run pytest tests/unit
```

To use the third-party Claude skills as well, run `uv run python -m scripts.install_skills`.

## Layout

| Path | Contents |
|---|---|
| `config/` | Sites, environments and suites |
| `src/` | `backend` (API clients), `frontend` (page objects) and `shared` (settings and rules) |
| `utilities/` | Verifications, and `integrations` with outside tools such as Allure |
| `tests/` | Tests by type, with fixtures in `tests/fixtures/` |
| `documents/` | Requirements and plans |
| `.claude/` | Claude Code skills and agents |

## Licence

MIT for this repository. Toolshop and SauceDemo belong to their owners and have their own terms.
