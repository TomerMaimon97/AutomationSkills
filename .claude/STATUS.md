# Status

**Now:** tests (track A) and Test Runner (track B), side by side.

## Done

- Foundation, private Toolshop in Docker, and our agents and skills
- API, UI, accessibility and load tests for the Toolshop home, login and account pages, with an Allure report
- Admin tests cannot run on public sites
- Test Runner server: test cases and bugs, history, owner login and its protections
- Test cases and bugs moved from documents into Test Runner

## Track A: tests

- [x] Cases planned for all 15 pages of Toolshop and SauceDemo
- [x] Cart and checkout API tests, reviewed: 15 cases, two of them reporting known defects
- [x] Checkout browser tests, with two purchases from start to finish, reviewed: 16 cases, and a guard that stops real orders on public sites
- [x] New customer journey, from the register page to the first invoice, reviewed: TC-0332
- [x] Register, account and contact tests, reviewed
- [ ] Home, category, product and rentals tests, reviewed: API tests done, browser tests to do
- [ ] Admin tests, reviewed
- [x] SauceDemo tests, reviewed
- [ ] Contract tests against the API specification
- [ ] More load tests and accessibility checks
- [ ] Smoke tests in Firefox and WebKit

## Track B: Test Runner

- [x] 1. Test cases and bugs live only in Test Runner, with a copy in `resources/starting_data.yaml`
- [x] 2. Website for test cases and bugs: list, detail, editing and history
- [x] 3. Its browser, API and accessibility tests, reviewed; dependency and code scans on GitHub
- [x] 4. Runs: upload the results of a finished run, and show them
- [x] 5. AI button that summarises runs and explains failures, for everyone, with daily limits
- [ ] 6. Deployed to Vercel and Supabase, with a smoke test and a tried rollback

Later: suites and manual results; Claude editing cases through MCP; starting runs from the website; full Allure reports; CSV and the savings page.

## Decisions

- Vercel hosts the website and its server; Supabase holds the database, login and files.
- Test Runner replaces the requirements and test plan documents. Requirements remain as IDs on cases and bugs, with their text in the case's description. The `documents` folder is gone; its last version is in Git history at `707b6d0`.
- Anyone may use the AI button, within a limit per visitor and one for the whole site.
- Each site has one manager for its pages and one for its API, so a test needs one import and one fixture instead of one per page. The Toolshop checkout stays outside, because its own fixture stops real orders on public sites.
- `tests/` holds only tests and fixtures. Load scenarios are in `src/pages/load`.
- Results arrive by upload first. Starting runs from the website comes later.

## Open points

- Step 6 is prepared: `vercel.json` builds with Vercel's own tool, the packaged server starts, and a security review of the server and website found nothing exploitable. It waits for the owner: a Vercel token that may create a project, the Supabase address and database connection, and the Google and GitHub login settings.
- After the first deployment: check that a made-up `x-vercel-forwarded-for` does not avoid the daily limit of the AI, and add the one free rate limit in Vercel's firewall.
- Before the AI is public: turn on Gemini billing with a budget limit. Its terms allow only the paid tier for visitors from the EU, UK and Switzerland, and on the free tier people may read what is sent. Until then `GEMINI_API_KEY` stays out of Vercel, which hides the button.
- Before starting runs from the website: where live progress is kept, because Vercel's server memory is not shared.
- Before showing the savings page: recheck Tuskr's and the other prices.

## Ideas for later

None yet.
