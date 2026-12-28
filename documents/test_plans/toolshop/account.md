# Account test plan

Requirements: [account.md](../../srs/toolshop/account.md)

A and B are two new customers. B owns the data, and A tries to reach it.

| Test case | Test | Requirements | Kind | Level | Environments | prod_safe | Smoke | Expected result |
|---|---|---|---|---|---|---|---|---|
| TC-0162 | `test_account_data_needs_a_valid_token` | ACCOUNT-01 | Security, Negative | API | all | yes | no | The profile, favourites, invoices and messages each get 401, both without a token and with a made-up one |
| TC-0163 | `test_changed_phone_number_is_kept` | ACCOUNT-02 | Happy path | UI | staging, preprod | no | yes | The page says "Your profile is successfully updated!", and shows the new number after a reload |
| TC-0164 | `test_saving_the_profile_keeps_the_other_details` | ACCOUNT-03 | State | UI | preprod | no | no | After only the phone number is changed on the page, `GET /users/me` returns the new number and the same name, email, birth date, street, city, state, country and postcode. The house number is also the same. **Known defect ACCOUNT-DEFECT-04:** it is empty |
| TC-0165 | `test_customer_reads_only_their_own_profile` | ACCOUNT-04 | Security | API | staging, preprod | no | no | `GET /users/{userId}` for B's ID: B gets 200 with B's email. A gets 404, without B's name or email in the body |
| TC-0166 | `test_customer_changes_only_their_own_profile` | ACCOUNT-04 | Security, State | API | staging, preprod | no | no | Two cases, `PUT` and `PATCH`. A's change to B's phone number gets 403, and B's profile is exactly as before. The same request from B gets 200, and B's profile shows the new number |
| TC-0167 | `test_wrong_current_password_is_refused` | ACCOUNT-05 | Security, Negative | UI | staging, preprod | no | no | The page shows a message about the current password and stays `/account/profile`. The old password still signs in through the API |
| TC-0168 | `test_new_password_that_breaks_a_rule_is_refused` | ACCOUNT-06 | Security, Negative, Edge | API | staging, preprod | no | no | Seven cases. 7 characters, no uppercase letter, no lowercase letter, no number, no symbol and a different confirmation each get 422, with an error that names the rule. The current password as the new one gets 400. After each, the old password still signs in |
| TC-0169 | `test_only_the_new_password_signs_in_after_a_change` | ACCOUNT-07, ACCOUNT-08 | Happy path, Security | UI | staging, preprod | no | no | After a change on the profile page, "Your password is successfully updated!" is shown and `/auth/login` opens. Through the API, the old password gets 401 and the new one 200 |
| TC-0170 | `test_favourite_can_be_added_and_removed` | ACCOUNT-09 | Happy path | UI | staging, preprod | no | no | Adding a product on its page shows "Product added to your favorites list.". The favourites page shows only that product, and after removing it says that there are no favourites, also after a reload |
| TC-0171 | `test_same_favourite_is_not_added_twice` | ACCOUNT-10 | State, Negative | UI | staging, preprod | no | no | The second attempt shows "Product already in your favorites list.", and `GET /favorites` returns the product once |
| TC-0172 | `test_customer_reads_only_their_own_favourites` | ACCOUNT-11 | Security | API | preprod | no | no | B's list holds the favourite, B can open it, and A's list is empty. When A opens it by its ID, the answer contains no user ID or product ID of B. **Known defect ACCOUNT-DEFECT-03:** A gets 200 with both |
| TC-0173 | `test_customer_cannot_remove_another_customers_favourite` | ACCOUNT-11 | Security, State | API | preprod | no | no | After A tries to delete B's favourite, it is still in B's list. A's answer was 404, as documented. **Known defect ACCOUNT-DEFECT-05:** it is 204 |
| TC-0174 | `test_customer_finds_only_their_own_invoices` | ACCOUNT-12 | Security | API | preprod | no | no | B's list, B's search for the invoice number and `GET /invoices/{invoiceId}` as B all return the invoice. A's list and the same search are empty, and A gets 404 for its ID |
| TC-0175 | `test_customer_reads_only_their_own_messages` | ACCOUNT-13 | Security | API | staging, preprod | no | no | B's list holds the message and B can open it. A's list is empty. When A opens it by its ID, the answer contains neither its text nor B's user ID |
| TC-0176 | `test_customer_cannot_reply_to_another_customers_message` | ACCOUNT-14 | Security, State | API | preprod | no | no | B's reply to B's own message is accepted and shown with it. After A also tries to reply, B's message still has only B's reply. **Known defect ACCOUNT-DEFECT-01:** A gets 201 and the reply is added |
| TC-0177 | `test_customer_cannot_change_another_customers_message_status` | ACCOUNT-15 | Security, State | API | preprod | no | no | After A tries to set it to `RESOLVED`, B still sees the status `NEW`. **Known defect ACCOUNT-DEFECT-02:** B sees `RESOLVED` |
| TC-0191 | `test_customer_cannot_change_another_customers_invoice` | ACCOUNT-16 | Security, State | API | preprod | no | no | Two cases, `PUT` with a full body and `PATCH` with a new billing street. As A, B's invoice ID gets 404, and B's invoice is exactly as before. In the `PATCH` case, the same request as B then gets 200, which proves that it was valid |
| TC-0192 | `test_customer_cannot_change_another_customers_order_status` | ACCOUNT-17 | Security, State | API | preprod | no | no | After A tries to set it to `ON_HOLD` with a message, B still sees the first status. **Known defect ACCOUNT-DEFECT-07:** B sees `ON_HOLD` |
| TC-0193 | `test_protected_account_fields_do_not_change_the_sign_in` | ACCOUNT-18 | Security, State | API | preprod | no, `intrusive` | no | Three cases. The customer sends `enabled` false, `failed_login_attempts` 5 or `totp_enabled` true for their own account. The next sign-in with the right password still gets 200 and does not ask for a code. **Known defect ACCOUNT-DEFECT-08:** it gets 403, gets 423 or asks for a code |
| TC-0194 | `test_customer_cannot_become_an_administrator` | ACCOUNT-18 | Security | API | preprod | no, `intrusive` | no | After the customer sends the role `admin` for their own account and signs in again, `GET /users` still gets 403 |

## Test data

- **Two customers:** A and B are both registered by the test through `POST /users/register`, and signed in through the API. The `account` and `session` fixtures give one customer, so a second pair is needed. Seeded accounts are never used.
- **House number** (TC-0164): register with one, which `Address` does not have yet.
- **Product:** any product from `GET /products`, read when the test runs.
- **Favourite** (TC-0172, TC-0173): `POST /favorites` as B, whose answer gives its ID.
- **Message** (TC-0175 to TC-0177): `POST /messages` as B, with a unique text, so that it can be searched for in A's answers.
- **Invoice** (TC-0174, TC-0191, TC-0192): `POST /carts`, add a product with `POST /carts/{id}`, then `POST /invoices` as B with `cash-on-delivery` and empty payment details. The address `Teststraat 1`, Laren, Gelderland, `NL`, `1012JS` is accepted; one whose parts do not match is refused with 422. Staging has no carts, so these tests run only on preprod.
- **Made-up token** (TC-0162): one like those in the login test data. It belongs to nobody.
- **Failed sign-ins:** at most one per account, because three lock it.
- **Protected fields** (TC-0193, TC-0194): one field per case and a new customer each time, because the account may be unusable afterwards. The status of the `PATCH` answer is not checked (Q7).
- **Known defects** were confirmed only on preprod, so their tests run only there.

## Not planned

- ACCOUNT-07, whether a password change ends other sessions: waits for Q3.
- ACCOUNT-06, leaked passwords: uses the same outside list as registration. TC-0158 checks it there.
- ACCOUNT-02, changing the email: waits for Q4.
- ACCOUNT-12, whether the invoice PDF is private: waits for Q5.
- ACCOUNT-13, the exact answer for another customer's message: waits for Q2. TC-0175 checks only that nothing is revealed.
- ACCOUNT-15, whether owners may change the status of their own message, and what a refusal looks like: wait for Q1. TC-0177 checks only that nothing changed.
- ACCOUNT-17, whether owners may change the status of their own order, and what a refusal looks like: wait for Q6. TC-0192 checks only that nothing changed.
- ACCOUNT-18, whether protected fields are refused or ignored: waits for Q7. The tests check only the effect.
- ACCOUNT-DEFECT-06, a database error shown to the customer: no requirement covers it. It needs one about internal details in errors.
- Attachments: the API offers no way to read one. Adding one to another customer's message is TC-0188 in the contact plan.
- Security, administrators reading customers' data: belongs to the admin plan.
- Security, hostile text in the profile, messages and replies: no requirement yet.
- State, an expired session: the login plan covers it.
- State, two sessions saving at once, double submit and the back button: no requirement describes them.
- Edge, long lists and pages: listed as not covered in the requirements.
- Failure, slow or failed requests: the requirements do not say what the pages show.
- Accessibility, axe and keyboard checks: no requirement yet. The register page was chosen for the first form scan.
- Compatibility: planned with the other smoke tests on Firefox, WebKit and mobile size.
- Performance: no limit has been agreed.
