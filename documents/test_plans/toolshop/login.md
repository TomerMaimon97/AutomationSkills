# Login test plan

Requirements: [login.md](../../srs/toolshop/login.md)

| Test case | Test | Requirements | Kind | Level | Environments | prod_safe | Smoke | Expected result |
|---|---|---|---|---|---|---|---|---|
| TC-0013 | `test_signing_in_opens_my_account` | LOGIN-01 | Happy path | UI | staging, preprod | no | yes | `/account` opens with the My account title, and the menu shows the new user's name |
| TC-0014 | `test_failed_sign_in_shows_an_error` | LOGIN-03 | Negative | UI | all | yes | yes | The API answers 401, the page stays `/auth/login` and says "Invalid email or password" |
| TC-0015 | `test_wrong_password_and_unknown_email_get_the_same_answer` | LOGIN-02 | Security, Negative | API | staging, preprod | no | no | Both get 401 with the error "Unauthorized", and the bodies are identical |
| TC-0016 | `test_locked_account_refuses_the_right_password` | LOGIN-04, LOGIN-06 | Security, Edge | API | staging, preprod | no | no | Three wrong passwords each get 401. The right password then gets 423 and the locked-account message, and still gets 423 after a successful password request |
| TC-0017 | `test_successful_sign_in_resets_the_failure_count` | LOGIN-05 | Edge, State | API | staging, preprod | no | no | Two wrong passwords, the right one, two wrong ones, the right one: both right ones get 200 |
| TC-0018 | `test_access_token_is_issued_for_300_seconds` | LOGIN-09 | Security | API | staging, preprod | no | no | `expires_in` is 300, and the token's own expiry is 300 seconds after its issue time, give or take one second |
| TC-0019 | `test_account_needs_a_new_sign_in_after_signing_out` | LOGIN-07 | State, Security | UI | staging, preprod | no | no | Signing out on the My account page opens `/auth/login`, and opening `/account` leads back to it |
| TC-0020 | `test_signing_out_in_the_shop_invalidates_the_token` | LOGIN-08 | Security | UI | staging, preprod | no | no | `GET /users/me` with the session's token gets 200 before signing out and 401 after. **Expected to fail because of LOGIN-DEFECT-01:** the second answer is 200 |
| TC-0021 | `test_api_logout_invalidates_the_token` | LOGIN-08 | Security | API | staging, preprod | no | no | After `GET /users/logout` gets 200, `GET /users/me` with the same token gets 401 |
| TC-0022 | `test_expired_session_is_renewed_without_signing_in` | LOGIN-10 | State | Network | all | yes | no | With an expired token stored and a mocked renewal, `/account/invoices` opens, its data request carries the new token and the login page is not shown |
| TC-0023 | `test_password_request_shows_a_readable_confirmation` | LOGIN-11 | Happy path | Network | all | yes | no | After a mocked success, a confirmation is shown that is neither empty nor the text key `page.forgot-password.confirm`. **Expected to fail because of LOGIN-DEFECT-02:** the key is shown |
| TC-0024 | `test_password_alone_does_not_open_an_account_with_totp` | LOGIN-15 | Security | API | preprod | no | no | Sign-in gets 200 with `requires_totp` true, and `GET /users/me` with the returned token gets 401 |
| TC-0025 | `test_valid_totp_code_completes_the_sign_in` | LOGIN-15, LOGIN-16 | Happy path | UI | preprod | no | no | After the password, the page asks for a code and stores no token. After the current code, My account opens |
| TC-0026 | `test_wrong_totp_code_is_refused` | LOGIN-17 | Negative, Security | UI | preprod | no | no | The page says "Invalid TOTP", stays `/auth/login` and stores no token |
| TC-0027 | `test_totp_sign_in_resets_the_failure_count` | LOGIN-05 | State, Edge | API | preprod | no | no | Two wrong passwords, a full sign-in with a code, one wrong password: the right password then gets 200, not 423. May fail, see below |
| TC-0028 | `test_sign_in_works_with_the_keyboard_only` | LOGIN-01 | Accessibility | UI | staging, preprod | no | no | From the email field, Tab reaches the password field and Enter submits; My account opens without the mouse |

TC-0027 comes from reading the private copy's code: only a sign-in without TOTP resets the count. This has not been confirmed by running it. If the test fails with 423, record a new defect; do not change the test.

## Test data

- **Own account:** every test marked `prod_safe` "no" registers one through `POST /users/register`, with a unique `example.com` email, a random password and all the fields the API needs. The password has 8 to 40 characters, with upper and lower case, a number and a symbol. The date of birth gives an age between 18 and 75. Seeded accounts are never used.
- **Unknown email:** a unique, unregistered `example.com` address (TC-0014, TC-0015). TC-0014 uses it instead of a wrong password so that it needs no account; TC-0015 proves that both get the same answer.
- **Account with TOTP** (TC-0024 to TC-0027): sign in, take `secret` from `POST /totp/setup`, then send a valid code to `POST /totp/verify`. These tests need the `totp` feature.
- **TOTP codes:** a small standard-library implementation of RFC 6238 is enough (Base32 secret, HMAC-SHA1, 30-second steps, 6 digits), so no new dependency. Check it in a unit test with the RFC's examples. The API also accepts the previous and next code, so a wrong code must differ from all codes near the current time.
- **Expired session** (TC-0022): two made-up tokens with the role `user`, one already expired and one still valid. The shop reads them without checking the signature. Mock `GET /users/refresh`, `GET /users/me` and `GET /invoices`, so nothing reaches the server.
- **Password request** (TC-0023): any email, with `POST /users/forgot-password` mocked, so no password is changed.

## Not planned

- LOGIN-04, the message on the login page: waits for Q6. TC-0016 checks it in the API.
- LOGIN-06, whether a lock ends by itself: waits for Q3. Unlocking by an administrator belongs to the admin plan.
- LOGIN-09, the refusal after 300 seconds: a real check must wait five minutes. The browser clock does not affect the server, a forged expired token would be refused for its signature, and a shorter lifetime would change the shared private copy. TC-0018 checks the lifetime that the server promises.
- LOGIN-10, the server's part: how long an expired token can be renewed waits for Q4, and needs the same wait.
- LOGIN-11, the exact wording: waits for Q5.
- LOGIN-12 and LOGIN-13: blocked by Q1.
- LOGIN-14: blocked by Q2.
- LOGIN-17, whether wrong codes lock the account: waits for Q7.
- LOGIN-DEFECT-03, a 500 with internal details when renewing without a token: no requirement covers it. It needs one; the contract tests in phase 5 should also find it.
- Negative, empty fields and badly formed emails: no requirement yet.
- Security, hostile text in the login fields: no requirement yet.
- Security, renewing the token given before the TOTP code: no requirement says what should happen.
- Security, another user's data: belongs to the account pages.
- Security, limits across many accounts or from one address: not covered by the requirements.
- State, double submit and two users at once: no requirement describes them.
- Failure, server errors and slow answers during sign-in: the requirements do not say what the page shows.
- Accessibility, axe checks: planned for phase 5, when the tool is added.
- Compatibility and performance: planned for phase 5.
