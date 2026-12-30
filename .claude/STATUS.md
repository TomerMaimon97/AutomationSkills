# Status

**Now:** Test Runner (track B). The tests (track A) are finished.

## Done

- Foundation, private Toolshop in Docker, and our agents and skills
- API, UI, accessibility and load tests for the Toolshop home, login and account pages, with an Allure report
- Tests can capture the network traffic of the browser, without queries or data; used in TC-0002
- Admin tests cannot run on public sites
- Tables of test data for the Toolshop and SauceDemo tests are CSV files, so a new row is a new test
- Flags for a run: `--suite`, `--testcase`, `--retries`, and `--users`, `--spawn-rate` and `--run-time` for load tests. The README has a command for each kind of test
- README as a showcase, with animated drawings in `.github/readme`. Its numbers are typed in by hand
- Test Runner server: test cases and bugs, history and its protections
- Test cases and bugs moved from documents into Test Runner
- One manager per site for the tests: `toolshop`, `runner` and `sauce`, instead of up to six fixtures per test
- Every test has a short description, and longer ones describe their flow
- One log for the tests and the Test Runner server, without secrets
- Every test reads from top to bottom like the accessibility test of the bug pages, in short blocks that act and then check

## Track A: tests

- [x] Cases planned for all 15 pages of Toolshop and SauceDemo
- [x] Cart and checkout API tests, reviewed: 15 cases, two of them reporting known defects
- [x] Checkout browser tests, with two purchases from start to finish, reviewed: 16 cases, and a guard that stops real orders on public sites
- [x] New customer journey, from the register page to the first invoice, reviewed: TC-0332
- [x] Register, account and contact tests, reviewed
- [x] Home, category, product and rentals tests, reviewed
- [x] SauceDemo tests, reviewed

Finished on 2026-12-28, at the owner's request: there are enough tests for a demo of skills. Left out: tests of the admin pages, of a failing server on the category, product and rentals pages, and of the API specification, more load and accessibility tests, and Firefox and WebKit.

## Track B: Test Runner

- [x] 1. Test cases and bugs live only in Test Runner, with a copy in `resources/starting_data.yaml`
- [x] 2. Website for test cases and bugs: list, detail, editing and history
- [x] 3. Its browser, API and accessibility tests, reviewed; dependency and code scans on GitHub
- [x] 4. Runs: upload the results of a finished run, and show them
- [x] 5. AI button that summarises runs and explains failures, for everyone, with daily limits
- [x] 6. Deployed to Vercel and Supabase, with a smoke test and a tried rollback
- [x] 7. Dashboard as the home page, a switch between the tested sites, dark colours, and AI questions about the chosen site
- [x] 8. Icons, calm movement, dashboard charts, a "How it works" drawing and a map of the sites. Checked by hand and with the existing tests; the map has no test of its own.
- [x] 9. Launcher: a page that plays a launch and makes an Allure report and a test report to download. Everything in it is simulated
- [x] 10. Test plans: the cases of each plan and whether they are automated. Changing one is refused, to show how it would work
- [x] 11. Integrations: the services around an automation repository, such as Jira, Tuskr and GitHub, and their MCP servers. The map now fits the window, and the header fits its nine links. Checked by hand from 390 to 1440 pixels, with axe and with the existing browser and accessibility tests; the page has no test of its own.
- [x] 12. Everyone can create, edit, archive and restore test cases and bugs, and change a status on the page of the record.
- [x] 13. An animated flow at the top of the integrations page, from the plan of a test cycle to its emails, and eight more services: five from Google, Jenkins, Postman and Grafana. Checked by hand from 390 to 1440 pixels in both colours, with axe and with the existing browser and accessibility tests; it has no test of its own.
- [x] 14. A demo of an MCP server of Test Runner, on the integrations page: Claude Code, Codex or another agent reviews a run, explains a failure or creates a plan. Everything in it is simulated. Checked by hand, with axe and with the existing tests; it has no test of its own.
- [x] 15. Launcher: load and stress launches, and an accessibility, a load and a stress report, each with its own layout and the logo, which the test report has too. Checked by hand from 390 to 1440 pixels, in print and with axe, and with the existing tests; it has no test of its own.
- [x] 16. A real MCP server for AI agents in `test_runner/mcp`, not switched on: 12 tools that read runs, plans, cases and bugs, explain failures, find gaps, and add cases and bugs. Checked by hand over stdio with a throwaway database, including refused input; it has no test of its own. Not in it yet: creating test plans and starting runs
- [x] 17. A livelier website. The integrations page has a second, bigger flow: four stories of a large company, played over a map of 19 tools, with a panel for each step and each tool. Everything in it is made up. Its small flow, agent demo and list of services answer the visitor too. Elsewhere: figures that count, a chart whose results can be hidden, results of a run by status, cases of a plan without a test, and a map that lights up around a page. The agent demo is gone from the dashboard, at the owner's request. Checked by hand from 390 to 1440 pixels in both colours, with less motion and with axe, and with the existing browser, API and accessibility tests; the new parts have no tests of their own.
- [x] 18. Inspector Hoot, an owl detective who walks along the bottom of every page, in place of the AI button. A speech bubble explains each kind of page at the first visit, and the chat has a bot, for help and live numbers, and the AI. Checked by hand from 390 to 1440 pixels in both colours, with axe, by keyboard, under the security policy of the site online, and with the existing tests, of which TC-0490 now checks the bot. The walk and the bubble have no test of their own.
- [x] 19. The detective can be picked up and dropped: he dangles, falls, bounces and shakes his head. He also walks while his bubble is open and after a chat, which used to stop him. His pause button shows only when he is pointed at, beside a new one that shrinks him to a circle at the bottom left, remembered in the browser. Checked by hand from 390 to 1440 pixels, by mouse, touch and keyboard, with less motion, with axe, and with the existing tests; it has no test of its own.
- [x] 20. Visitors can add, edit and remove test plans, and remove test cases and bugs. All their changes stay in their own browser, with a note that says so and a button that undoes them all. The server refuses changes without the owner's token. Checked by hand with the network recorded: nothing is sent, and another browser sees nothing. Also with full and broken storage, by keyboard, from 390 to 1440 pixels in both colours and with axe, and with the existing tests, of which TC-0033 and TC-0335 now check this. Plans and Remove have no test of their own.
- [x] 21. An introduction at the top of the dashboard: what this website is, and the folders of the repository with links to GitHub. Checked by hand from 390 to 1440 pixels in both colours, with less motion, by keyboard and with a failing server, and with the existing dashboard, assistant and accessibility tests; it has no test of its own.
- [x] 22. A page about Tomer, from the CV: a skill that a visitor chooses shows the jobs that used it and working examples in this project. The figures at the top are about the whole career, and each result of one job stands beside that job, with the logo of the company. It has a link in the header and on the dashboard, a CV to download, and an answer of the detective. Below 1376 pixels the header has no icons, so that ten links fit on one line. Checked by hand from 390 to 1440 pixels in both colours, by keyboard, with less motion and with axe, and with the existing browser, API and accessibility tests; it has no test of its own.
- [x] 23. A clearer dashboard: one story in six sections, with a menu that follows it: a floating card with icons that stays halfway down the window, or a row under the header on a narrow screen. Each section lies on a card, and the page and its cards have different colours. New are an estimate of the hours that the tests save, with sliders and a break-even chart, tiles filled to their automated share, and bugs by the part of the site at fault. The list of folders moved to the end, and "Results over time" needs three runs. Checked by hand from 390 to 1440 pixels in both colours, with less motion, by keyboard, at the ends of the sliders and with a failing server, and with the existing dashboard, assistant and accessibility tests; the new parts have no tests of their own.
- [x] 24. The floating menu is also on the pages about Tomer, of the test plans and of the integrations, from one shared part in `test_runner/web/src/sections`. The mark of the current section slides to the one that a visitor chooses, and the mark in the header slides to the new page. The charts have petrol, orange, plum and ochre instead of colder colours, and the tiles and bars are warm like the page. Checked by hand from 390 to 1440 pixels in both colours, with less motion and with axe, and with the existing browser and accessibility tests; it has no test of its own.
- [x] 25. A more modern background, at the owner's request: the whole website is cool slate instead of sand and brown, and less bright in light colours. The introduction of the dashboard is a dark band in both modes, and orange stays the one signal colour. Checked by hand at 1440 pixels in both colours and at 390, with axe on ten pages in both colours, with calculated contrast, and with the existing browser and accessibility tests; it has no test of its own.
- [x] 26. The map no longer blinks when a box is pointed at: React Flow hid all boxes to measure them again at each hover, so now they state their size. Its cases, bugs and automated shares were compared with Git and the tests, and all match. Checked by script at 1440 and 390 pixels: no box is hidden, and the lines, the highlight, another site and the links work. It has no test of its own. Not online yet.
- [x] 27. The small flow on the integrations page explains a step in a line under the flow, at the owner's request, because its tooltips covered the steps beside it. The bigger flow no longer blinks at each step, which had the same cause as the map. Checked by script at 390, 1024 and 1440 pixels, by mouse and keyboard; it has no test of its own. Not online yet.

Later: suites and manual results; Claude editing cases through MCP; starting runs from the website; full Allure reports; CSV and the savings page.

## Track C: cyber security

A showcase of penetration testing, asked for by the owner as an exception to "enough tests". Runs only against the private copies, never a public or deployed site.

- [x] 1. Penetration tests in `tests/cs`, one file per page, all over HTTP. Toolshop: forged and tampered JWTs, weak signing keys, hostile and wrong-typed credentials, TOTP guessing, email enumeration, SQL injection through list parameters and timing, client-sent price and order totals, cross-customer invoices, and disguised or path-traversal uploads. Test Runner: a valid token in a cookie or the URL, a method-override header and DELETE, a forged Origin and Host, injection through the cases search, encoded path traversal, and an oversized upload. Cases TC-0572..TC-0593. Only the protective-header check is prod-safe; the rest are `security` and `intrusive`, so `RunPolicy` keeps them off public sites.
- [x] 2. An OWASP ZAP scan (`ZapScanner`) of each private copy, in Docker, reaching one local site through a read-only nginx gateway that allows only GET and HEAD. It refuses any non-private environment and skips when the image is absent. TC-0581 and TC-0592. A unit test proves a serious finding would fail a scan.
- [x] 3. A `cs` suite, offered by the private copies; the header check also runs on Toolshop prod. Run with `uv run pytest --suite cs --env preprod`.

## Decisions

- Vercel hosts the website and its server; Supabase holds the database.
- Test Runner replaces the requirements and test plan documents. Requirements remain as IDs on cases and bugs, with their text in the case's description. The `documents` folder is gone; its last version is in Git history at `707b6d0`.
- Anyone may use the AI, within a limit per visitor and one for the whole site.
- The detective is an owl, because owls hunt bugs, and our own drawing. The bot answers first, because it is free and sends nothing away. It never passes a question to the AI by itself: the visitor chooses that. It answers from fixed texts and the public API, so the server did not change.
- The detective keeps moving, at the owner's request. It has a pause button, stands still when pointed at, and does not walk for visitors who ask for less motion. The pause and shrink buttons show only on hover, at the owner's request, and also for the keyboard; a touch screen has no hover, so there they always show. A new bubble stands still for six seconds before it walks along.
- Each site has one manager, at the owner's request, with its pages, API, network and test setup. A test takes that and its data, nothing else of the site. The Toolshop checkout is part of it since 2026-12-29, but still comes only from its own fixture, whose guard stops real orders on public sites. `axe_scanner` stays separate, because it must stop animations before a page opens.
- The managers that construct the pages of a site lie beside those pages, as `<site>_manager.py`, at the owner's request.
- `tests/` holds only tests and fixtures. Load scenarios are in `src/pages/load`.
- Functions take values and objects, never other functions, at the owner's request; only a library may demand one. A unit test checks it. The React code of the website is exempt, because React passes click handlers as functions.
- Tests that follow two paths, such as TC-0217, TC-0222 and TC-0124, stay one test each, because splitting them needs new test cases.
- The command-line scripts are in `src/scripts`, to keep the root clean.
- Tests carry only marks that select them, protect a site or do work. Requirement IDs are on the cases in Test Runner, not on the tests.
- The site is chosen once, in the header, for the whole website, and is part of the address of the dashboard and the lists. On one case, bug or run, another site opens its list; a form stays open, so nothing typed is lost. Colours follow the computer until the visitor chooses.
- Load tests allow at most 50 users and 5 minutes, set in the environment's file, because Docker and Locust share one computer. Retries are off unless asked for, at most 3, and never apply to load tests.
- Tables of test data are CSV files in `resources/test_data`, read with pandas at the owner's request. A mistake in a file stops the run instead of losing a test. Data of unit tests stays in Python, because much of it is not text.
- The log uses Python's own `logging`, behind `Logger`, instead of another package.
- A bug says which part of the site is at fault: the UI, the API, the database or the infrastructure. The first 61 were sorted by their descriptions; corrections go through the local API.
- Icons come from Lucide and the map from React Flow, both open source and free. Its makers ask free users to keep the "React Flow" credit, so it stays. Charts and movement are our own CSS, without a package. Visitors who ask for less motion get none.
- The AI answers through OpenRouter with free NVIDIA models instead of Gemini, because the site is only a demo for a few reviewers. The key cannot spend money, and allows 50 questions a day. NVIDIA may keep and learn from what is sent, so the site says so; only data that is already public is sent.
- Results arrive by upload first. Starting runs from the website comes later.
- Launcher starts nothing. Tests in the latest uploaded run of the chosen site and environment end as they did there, and the rest are made up. Its nodes follow the real limits of parallel tests in `config/sites`. The page and both reports say that it is a demo. Allure's Google Analytics is left out of its report.
- The accessibility report shows the open bugs of the scanned cases as known problems, by the text "axe rule:" in their descriptions, and what a failed scan found as new. Load figures are made up. Load and stress are offered only for Toolshop on preprod, within the limits of its settings. No limit on response times was agreed, so the stress report has a rule of its own and says so: a step holds until over 1% of its requests fail or its 95% response time is over three times that of the first step.
- Launcher took the place of the "Sign in" button. Signing in is gone from the website, and JWT from the server. On the owner's computer a random token replaces JWT.
- Everyone can try every change on the website, without an account, but it is saved only in their own browser, because this is an example website. This replaces the shared changes with a daily limit, at the owner's request. It also holds on the owner's computer: real records change only through the API with the local token. The dashboard, the map and the AI count only the shared records. TC-0036, which checked that visitors see no buttons, is archived.
- The integrations page only explains and connects to nothing. Each service is marked "Used here" or "Example", because the site is public. No official MCP server for Tuskr was found, so the page links to a community one and says so.
- The flow on the integrations page keeps moving, at the owner's request, until paused. It has a pause button, and rests when it is off screen. It shows an example of a team's setup, and says that this project has no nightly run.
- The bigger flow plays one story at a time and stops at its end, because one bug is easier to follow than a map where everything moves. From 1100 pixels the whole map is shown; below that it follows the story. Its services, stories and layout are data in `src/company`, and a misspelt tool stops the build.
- The website may move more, at the owner's request: this replaces the rule that movement happens once. It stays short, loops only in the flows and the detective, which can be paused, and is off for visitors who ask for less motion.
- The website only plays made-up conversations with the MCP server, and says so. The address there ends in `.example`, which can never exist, so nobody connects by mistake.
- The real MCP server exists but is not switched on, at the owner's request: no agent is set up to start it, and it is not online. It runs only on this computer, without a port, with a local database. The rules of the test plans moved to `plans.json`, which the website and this server share.
- The dashboard leads with real results, then an estimate of the time saved, at the owner's request. It is marked as an estimate, visitors can change its assumptions, and it shows no money. It counts writing each test and 5 minutes of upkeep a month, because leaving those out would flatter the tests.
- The page has a colour of its own, darker than its cards in light colours and lighter than before in dark ones, on the whole website, at the owner's request: before, page and cards were the same near-white or near-black. The menu of the dashboard is a floating card, which the owner chose from four drawings. The downloaded reports keep their own colours. Since step 25 these colours are cool slate, because the owner found the sand too bright and old.
- The menu of sections is only on pages of several screens. A case, a bug and a run fit on about one, so a menu would have nowhere to go. The sliding mark uses anchor positioning of CSS, without a package; an older browser shows the mark without sliding.
- Test plans are rules over the cases in the website's code, not records. What a visitor changes in one is kept in their browser, beside the rule.
- The page about Tomer shows the email address, LinkedIn and GitHub, but never the phone number, because the site is public. The CV to download is a copy with the number deleted, not covered. A skill names a job only where the CV does or the owner confirmed it, and an example only where this project really uses it.
- The penetration tests are a showcase the owner asked for, after "enough tests", and run only against the private copies. They keep the API level and the `security` and `intrusive` tags; a new level would change the database and the website for little gain. The folder and suite are named `cs`, at the owner's request (earlier `cyber_security`); a space would break Python paths and commands. When an attack finds a real bug of a tested site, the correct check stays and is wrapped in `KnownDefect`; a weakness in Test Runner itself is fixed instead.
- The ZAP scan runs in Docker through a read-only gateway that allows only GET and HEAD and reaches one local port, so it can never delete products, call Toolshop's `POST /refresh`, or touch the owner's live copy on port 8000. Raw ZAP reports are not attached, because reports are public; only the rule, risk, method and path of each alert are. The image is a 1.2 GB download, so the scan skips when it is absent, and a unit test proves the parser would still fail on a serious finding.

## Open points

- Test Runner is online since 2026-12-28 at https://automation-test-runner.vercel.app. The smoke test passed, and a rollback and the way back were tried. Everything up to step 23 is online since 2026-12-30, from commit `4792189` with the skills of `9e8db26`, and passed the smoke test, except the MCP server of step 16, which stays off. To go back to step 23 without those skills: `vercel rollback automation-test-runner-5z8q5a563-tomermaimon97.vercel.app`, to step 22: `vercel rollback automation-test-runner-ewe4n1pnc-tomermaimon97.vercel.app`, to its first version: `vercel rollback automation-test-runner-fv9kfilxr-tomermaimon97.vercel.app`, to step 21: `vercel rollback automation-test-runner-8jluym6uv-tomermaimon97.vercel.app`, to step 20: `vercel rollback automation-test-runner-5objj2cp8-tomermaimon97.vercel.app`, to step 19: `vercel rollback automation-test-runner-h6tv6n321-tomermaimon97.vercel.app`, to step 18: `vercel rollback automation-test-runner-459m2iq7z-tomermaimon97.vercel.app`, to step 17: `vercel rollback automation-test-runner-c8c38val5-tomermaimon97.vercel.app`, and to step 15: `automation-test-runner-cs8ajf4ht-tomermaimon97.vercel.app`. The test cases online match Git, except the new texts of TC-0033, TC-0034, TC-0334 and TC-0335. Seven bugs online still differ in their environments or test cases. The owner can now delete `SUPABASE_URL`, `SUPABASE_KEY` and `OWNER_ID` in Vercel.
- `main` with the cyber-security showcase (Track C) is online since 2026-12-30, from commit `8b0763f`, deployment `automation-test-runner-391jzmhf4-tomermaimon97.vercel.app`; it passed a smoke check (home and `/api/cases` both 200). The pen tests are backend-only and change nothing the site shows. To roll back to the version before it: `vercel rollback automation-test-runner-iwv8ylfw4-tomermaimon97.vercel.app`.
- The 22 cyber cases (TC-0572..TC-0593) were imported into the production Supabase database on 2026-12-31 with `src.scripts.import_records`, so the website now lists them; no redeploy was needed, since the site reads cases live. The import is additive and nothing is deleted. Their `linked_test` points at `tests/cs/...` after the folder rename.
- The floating menu and the new colours are online since 2026-12-31, from commit `c2e5694`, deployment `automation-test-runner-9yvh2o1dj-tomermaimon97.vercel.app`, and passed the smoke test. To go back to the version before: `vercel rollback automation-test-runner-391jzmhf4-tomermaimon97.vercel.app`.
- Step 24 is online since 2026-12-31, from commit `10b3685`, deployment `automation-test-runner-lzokg9ado-tomermaimon97.vercel.app`, and passed the smoke test. To go back to the version before: `vercel rollback automation-test-runner-9yvh2o1dj-tomermaimon97.vercel.app`.
- Step 25 is online since 2026-12-31, from commit `793fa94`, deployment `automation-test-runner-5qoo4woba-tomermaimon97.vercel.app`, and passed the smoke test. To go back to step 24: `vercel rollback automation-test-runner-lzokg9ado-tomermaimon97.vercel.app`.
- Before starting runs from the website: where live progress is kept, because Vercel's server memory is not shared.
- Before showing the savings page: recheck Tuskr's and the other prices.

## Ideas for later

None yet.
