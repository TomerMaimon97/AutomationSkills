# Register test plan

Requirements: [register.md](../../srs/toolshop/register.md)

| Test case | Test | Requirements | Kind | Level | Environments | prod_safe | Smoke | Expected result |
|---|---|---|---|---|---|---|---|---|
| TC-0150 | `test_registering_opens_the_login_page` | REGISTER-01 | Happy path | UI | preprod | no | yes | With every field valid, `POST /users/register` gets 201 and `/auth/login` opens. The API then signs the new customer in with the email and password that were typed |
| TC-0151 | `test_new_account_can_sign_in_and_its_password_is_not_returned` | REGISTER-02, REGISTER-03 | Happy path, Security | API | staging, preprod | no | yes | 201, with neither a password field nor the password's text anywhere in the body. Signing in gets 200, and `GET /users/me` returns the registered name and email |
| TC-0152 | `test_empty_form_names_every_field` | REGISTER-04 | Negative | UI | preprod, prod | yes | no | Each of the 12 fields shows that it is required, the page stays `/auth/register` and no registration is sent |
| TC-0153 | `test_registered_email_is_refused` | REGISTER-05, REGISTER-06 | Negative, State | API | staging, preprod | no | no | Two cases, the same email as registered and in upper case, with another password: 409 and "A customer with this email address already exists." The first password still signs in, and the second one gets 401 |
| TC-0154 | `test_shop_says_that_the_email_is_taken` | REGISTER-05 | Negative | UI | preprod | no | no | The page stays `/auth/register` and says "A customer with this email address already exists." |
| TC-0155 | `test_password_that_breaks_a_rule_is_refused` | REGISTER-07, REGISTER-08 | Negative, Edge, Security | API | staging, preprod | no | no | Five cases, each breaking one rule: 7 characters, no uppercase letter, no lowercase letter, no number, no symbol. Each gets 422 with an error for the password only, which names that rule. The same email can then be registered with a valid password, so nothing was stored |
| TC-0156 | `test_values_at_their_limits_are_accepted` | REGISTER-07, REGISTER-15 | Edge | API | staging, preprod | no | no | Three cases: a password of exactly 8 characters, a first name of 40, a last name of 20. Each gets 201, the account signs in, and `GET /users/me` returns the whole name |
| TC-0157 | `test_name_over_its_limit_is_refused` | REGISTER-15 | Negative, Edge | API | staging, preprod | no | no | Two cases, a first name of 41 characters and a last name of 21: 422 with an error for that field only, which names its limit (40 or 20) |
| TC-0158 | `test_leaked_password_is_refused` | REGISTER-09 | Security, Negative | API | preprod | no | no | `Password1!`, which meets every other rule, gets 422 with an error for the password that asks for another one. **Needs the internet**, see Test data |
| TC-0159 | `test_form_states_the_password_rule_that_was_broken` | REGISTER-10 | Negative | UI | preprod | yes | no | Two cases. In both, no registration is sent and the password error is visible. For 6 characters it says that at least 8 are needed. **Known defect REGISTER-DEFECT-01:** it says 6. For a password without a symbol it says that a symbol is missing. **Known defect REGISTER-DEFECT-02:** it says "invalid characters" |
| TC-0160 | `test_form_names_a_badly_formed_email_or_phone` | REGISTER-14 | Negative | UI | preprod, prod | yes | no | Two cases, the email `abc` and the phone number `abc`: only that field shows an error, "Email format is invalid" or "Only numbers are allowed.", and no registration is sent |
| TC-0161 | `test_register_page_has_no_severe_accessibility_problems` | REGISTER-16 | Accessibility | Accessibility | preprod | yes | no | Three cases, each a scan after an empty form is submitted. The rule `button-name` finds nothing. **Known defect REGISTER-DEFECT-03:** the password button has no name. The rule `list` finds nothing. **Known defect REGISTER-DEFECT-04:** the password rules are nested wrongly. All other rules find nothing serious or critical, except the language button that TC-0029 already accepts |
| TC-0189 | `test_registration_keeps_every_detail` | REGISTER-17 | Happy path, State | UI | preprod | no | no | After registering through the form, `GET /users/me` returns the name, birth date, phone number, street, city, state, country and postcode that the form held. It also returns the house number. **Known defect REGISTER-DEFECT-05:** it is empty |
| TC-0190 | `test_form_says_that_the_server_failed` | REGISTER-18 | Failure | UI | preprod | yes | no | After a mocked 500, the page stays `/auth/register` and keeps the typed email. An error is shown that is not empty. **Known defect REGISTER-DEFECT-06:** nothing is shown |

## Test data

- **Accounts:** `AccountFactory` builds each one with a unique `example.com` email and a random password. Seeded accounts are never used.
- **One broken rule at a time** (TC-0155, TC-0157): start from a valid account and change one value, so that no other rule can cause the refusal. Make the 7-character password from all four kinds of character.
- **8-character password** (TC-0156): choose all 8 characters at random, with at least one of each kind. The factory's fixed start `Aa1!` leaves only four random ones, which makes a leaked password more likely.
- **Leaked password** (TC-0158): the API asks the public list at `api.pwnedpasswords.com`. When the API container has no internet, it accepts the password (Q5), so the test then fails with 201. That means "no internet", not a shop defect.
- **Full form** (TC-0150, TC-0154, TC-0159, TC-0160, TC-0189, TC-0190): country `NL`, postcode `1012JS` and house number `1`. The postcode lookup then fills in street, city and state. Wait for its answer before going on, or it may replace typed values.
- **Tests that send nothing** (TC-0152, TC-0159, TC-0160): intercept `POST /users/register`, so that a broken form check cannot create an account on a public site.
- **Server failure** (TC-0190): answer `POST /users/register` with status 500 and the body `{"message": "Server Error"}`. Nothing reaches the server.
- **Accessibility cases** (TC-0161): each known defect is its own case, because a known defect ends the test at that check.
- **Environments:** the form tests need `postcode_lookup`, which staging lacks. Known defects were confirmed only on preprod, so their tests run only there.

## Not planned

- REGISTER-04, which fields the API must require: waits for Q4.
- REGISTER-09, what happens when the list of leaked passwords cannot be reached: waits for Q5.
- REGISTER-11: blocked by Q1.
- REGISTER-12: blocked by Q2.
- REGISTER-13: blocked by Q3.
- REGISTER-14, whether the API refuses letters in a phone number: waits for Q6.
- State, double submit and the back button: no requirement describes them. TC-0153 covers a repeated registration.
- Security, hostile text in the fields: no requirement yet.
- Security, limits on how many accounts one visitor may create: listed as not covered in the requirements.
- Security, login and roles: registration is public. Another customer's data is in the account plan.
- REGISTER-18, the exact wording: waits for Q7.
- Failure, a slow answer or a failed postcode lookup: the requirements do not say what the page shows.
- Accessibility, keyboard use: no requirement yet. The login plan checks a form by keyboard.
- Compatibility: planned with the other smoke tests on Firefox, WebKit and mobile size.
- Performance: no limit has been agreed.
