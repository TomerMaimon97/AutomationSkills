# Login test plan

Requirements: [login.md](../../srs/saucedemo/login.md)

SauceDemo gets a small smoke set, because it is someone else's public site.

| Test case | Test | Requirements | Kind | Level | Environments | prod_safe | Smoke | Expected result |
|---|---|---|---|---|---|---|---|---|
| TC-0266 | `test_standard_user_opens_the_products` | LOGIN-01 | Happy path | UI | prod | yes | yes | `/inventory.html` opens and lists products |
| TC-0267 | `test_refused_sign_in_shows_the_reason` | LOGIN-02, LOGIN-03, LOGIN-04 | Negative | UI | prod | yes | no | The page stays the sign-in page and gives the reason: `locked_out_user` has been locked out, a wrong password does not match any user, an empty username or password is required |
| TC-0268 | `test_shop_pages_need_a_sign_in` | LOGIN-05 | Security | UI | prod | yes | no | Signed out, `/inventory.html`, `/cart.html`, `/checkout-step-one.html` and `/checkout-complete.html` each lead to the sign-in page, with a message that the user must be logged in |
| TC-0269 | `test_logging_out_closes_the_shop` | LOGIN-06 | State, Security | UI | prod | yes | no | Logging out opens the sign-in page, and opening `/inventory.html` leads back to it |

## Test data

- **Users:** `standard_user` and `locked_out_user`, published on the sign-in page. Nothing is created. The site's user is shared, but each browser keeps its own session and cart.
- **Password:** published on the same page for all users, so it is public test data and not a secret. Keep it once, in `resources/test_data/saucedemo/login_page.py`, with a comment that gives the source. Do not use an environment variable: tests of public sites must run without any settings.
- **Reports:** the password is still a password field. Give it `field(repr=False)`, keep it out of step names, and never pass it to a verifier.
- **Wrong password** (TC-0267): a random one for `standard_user`. One attempt per run.

## Not planned

- Edge, spaces and capitals in the username, and State, the length of a session: not covered by the requirements.
- Security, repeated failures and hostile text: no requirement, and attack-style input may not be sent to a public site.
- `problem_user`, `performance_glitch_user`, `error_user` and `visual_user`: wait for Q1.
- Failure, a slow or failing site: no requirement describes it.
- Accessibility: no requirement covers it, and the site's settings have no accessibility suite.
- Compatibility: no separate tests. TC-0266 is the smoke test to run in other browsers.
- Performance: load tests never run on public sites.
