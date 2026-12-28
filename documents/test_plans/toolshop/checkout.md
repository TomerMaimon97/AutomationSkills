# Checkout test plan

Requirements: [checkout.md](../../srs/toolshop/checkout.md)

Rules and sums of the cart are in the [cart plan](cart.md). Staging has no cart calls, so nothing here runs there. An order cannot be deleted, so tests that place a real one run on preprod only. Tests that mock the order call place none.

| Test case | Test | Requirements | Kind | Level | Environments | prod_safe | Smoke | Expected result |
|---|---|---|---|---|---|---|---|---|
| TC-0113 | `test_cart_step_shows_lines_discounts_and_total` | CHECKOUT-01 | Happy path | UI | preprod, prod | yes | yes | Each line shows its name, quantity, unit price and line total. The discount and total match the worked-out amounts for two baskets: a rental with an ordinary product and a location, and two eco-friendly products |
| TC-0114 | `test_quantity_outside_the_range_is_corrected` | CHECKOUT-02 | Edge, Negative | UI | preprod, prod | yes | no | 0 and -2 become 1, and 100 becomes 99 with the message "You can order at most 99 of this product." The API's cart then holds the corrected quantity |
| TC-0115 | `test_removing_the_last_product_ends_the_checkout` | CHECKOUT-03 | Edge, State | UI | preprod, prod | yes | no | The page says "The cart is empty. Nothing to display." and has no button to continue |
| TC-0116 | `test_guest_form_names_what_is_wrong` | CHECKOUT-05 | Negative | UI | preprod, prod | yes | no | An empty form names the email, first name and last name. A badly formed email is named as such. Neither offers the next step, and the corrected form does |
| TC-0117 | `test_signing_in_during_checkout_keeps_the_cart` | CHECKOUT-06 | State | UI | preprod | no | no | After signing in, the page is still `/checkout`, the menu shows the user's name, and the cart step shows the same product and quantity |
| TC-0118 | `test_address_step_needs_every_required_field` | CHECKOUT-07 | Negative | UI | preprod, prod | yes | no | With a complete address the next step is available. Emptying any one of the six fields blocks it, one case per field |
| TC-0119 | `test_postcode_and_house_number_fill_in_the_address` | CHECKOUT-08 | Happy path | UI | preprod, prod | yes | no | The lookup asks for the entered country, postcode and house number, and the street, city and state show its mocked answer |
| TC-0120 | `test_order_contains_the_house_number` | CHECKOUT-07 | Happy path | UI | preprod, prod | yes | no | The mocked order request holds the house number in one of its address fields. **Known defect CHECKOUT-DEFECT-05:** it is missing |
| TC-0121 | `test_payment_check_accepts_only_valid_details` | CHECKOUT-11, CHECKOUT-12, CHECKOUT-13, CHECKOUT-14, CHECKOUT-15 | Happy path, Negative, Edge | API | preprod, prod | yes | no | Every row of the decision table below: valid details get 200, and invalid ones get 422 with an error for the named field |
| TC-0122 | `test_untouched_payment_details_cannot_be_confirmed` | CHECKOUT-11, CHECKOUT-12, CHECKOUT-13, CHECKOUT-14 | Negative | UI | preprod, prod | yes | no | For each of the four methods that need details, Confirm is disabled until they are entered. **Known defect CHECKOUT-DEFECT-07:** it is enabled |
| TC-0123 | `test_another_payment_method_needs_a_new_approval` | CHECKOUT-19 | State, Security | UI | preprod, prod | yes | no | Cash on delivery is approved, then the shopper switches to gift card, enters valid details and confirms once. The page sends a new payment check and no order. **Known defect CHECKOUT-DEFECT-03:** it sends the mocked order without a check |
| TC-0124 | `test_refused_order_is_not_shown_as_paid` | CHECKOUT-10 | Failure | UI | preprod, prod | yes | no | When the mocked order call answers 422 or 500, or the connection fails, no confirmation is shown and the page shows an error. **Known defect CHECKOUT-DEFECT-02:** no error is shown and "Payment was successful" stays |
| TC-0125 | `test_one_cart_makes_one_order` | CHECKOUT-17 | State, Edge | API | preprod | no | no | Ordering the same cart a second time gives no second invoice number: the answer has none, or the first one. **Known defect CHECKOUT-DEFECT-01:** it has a new one |
| TC-0126 | `test_guest_can_buy_a_product` | CHECKOUT-04, CHECKOUT-15, CHECKOUT-16 | Happy path | End-to-end | preprod | no | yes | The confirmation shows the invoice number from the API's answer. That answer has the ordered product, quantity and total. The cart badge is gone, and reading the cart in the API gets 404 |
| TC-0127 | `test_signed_in_purchase_appears_in_the_account` | CHECKOUT-06, CHECKOUT-11, CHECKOUT-16 | Happy path | End-to-end | preprod | no | no | After signing in at checkout and paying by bank transfer, the invoices page lists one invoice, with the number from the confirmation and the total from the cart step |
| TC-0128 | `test_invoice_hides_the_card_details` | CHECKOUT-20 | Security | UI | preprod | no | no | The invoice page of a card order shows neither the full card number nor the CVV. **Known defect CHECKOUT-DEFECT-08:** it shows both |
| TC-0129 | `test_checkout_has_no_new_severe_accessibility_problems` | CHECKOUT-21 | Accessibility | Accessibility | preprod, prod | yes | no | A scan of each step (cart, sign-in, guest, address, payment) finds no serious or critical problem except CHECKOUT-DEFECT-11, CHECKOUT-DEFECT-12 and HOME-DEFECT-04 |
| TC-0130 | `test_product_can_be_removed_with_the_keyboard` | CHECKOUT-21, CHECKOUT-03 | Accessibility | UI | preprod, prod | yes | no | From the quantity field, Tab reaches the remove button, and Enter removes the product. **Known defect CHECKOUT-DEFECT-10:** the button cannot get the focus |

## Decision table for the payment check

Test data for TC-0121. Each invalid row changes one field of the valid row, so only one rule can cause the refusal.

| Method | Case | Changed value | Expected |
|---|---|---|---|
| Bank transfer | Valid | Bank `Fake Bank`, account name `Jo O'Test-Jr. 2`, number `1234567890` | 200 |
| Bank transfer | Digit in the bank name | `Bank 1` | 422, `bank_name` |
| Bank transfer | Other sign in the account name | `Jo@Test` | 422, `account_name` |
| Bank transfer | Letter in the account number | `12a` | 422, `account_number` |
| Bank transfer | Missing account number | none | 422, `account_number` |
| Credit card | Valid, CVV of 3 | `1111-2222-3333-4444`, two years ahead, `123`, `Jo Test` | 200 |
| Credit card | Valid, CVV of 4 | `1234` | 200 |
| Credit card | CVV of 2 | `12` | 422, `cvv` |
| Credit card | CVV of 5 | `12345` | 422, `cvv` |
| Credit card | Number without hyphens | `1111222233334444` | 422, `credit_card_number` |
| Credit card | One digit too few | `1111-2222-3333-444` | 422, `credit_card_number` |
| Credit card | Expired | last month | 422, `expiration_date` |
| Credit card | Month 13 | `13/` and a future year | 422, `expiration_date` |
| Credit card | Digit in the holder's name | `Jo 1` | 422, `card_holder_name` |
| Gift card | Valid | `TEST0000TEST0000`, `AB12` | 200 |
| Gift card | Number of 15 | `TEST0000TEST000` | 422, `gift_card_number` |
| Gift card | Number of 17 | `TEST0000TEST00001` | 422, `gift_card_number` |
| Gift card | Hyphen in the number | `TEST-000TEST0000` | 422, `gift_card_number` |
| Gift card | Code of 3 | `AB1` | 422, `validation_code` |
| Gift card | Code of 5 | `AB123` | 422, `validation_code` |
| Buy now, pay later | Valid, one case each | 3, 6, 9 and 12 instalments | 200 |
| Buy now, pay later | No choice | none | 422, `monthly_installments` |
| Cash on delivery | Valid | no details | 200 |

## Test data

- **Cart:** created through the API, with products chosen as in the cart plan. The page finds it through `cart_id` in the browser's session storage. TC-0126 adds its product on the product page instead, because that is part of the journey.
- **Expected amounts** (TC-0113): worked out from the API's prices as in the cart plan. A shown amount may differ from the exact one by at most half a cent.
- **Guest:** made-up names and a unique `example.com` email.
- **Own account** (TC-0117, TC-0127, TC-0128): registered through the API as in the login plan. Seeded accounts are never used.
- **Address:** country NL and postcode `1234AB`. Tests that place a real order keep the city that the lookup returns, because other cities may be refused. TC-0120 uses house number 4711, which must not occur in any other address field.
- **Mocked lookup** (TC-0118 to TC-0120, TC-0122 to TC-0124): a fixed made-up address, so no test depends on the generated one.
- **Mocked order** (TC-0120, TC-0123, TC-0124): the mock covers both `POST /invoices` and `POST /invoices/guest`, and is set before the page opens. Without it these tests would place real orders on prod. TC-0123 and TC-0124 also mock the payment check.
- **Card order** (TC-0128): placed through `POST /invoices` with the test account's token and the made-up card `1111-2222-3333-4444` with CVV `987`. The page is opened at `/account/invoices/{id}`.

## Not planned

- CHECKOUT-02, fractions, with CHECKOUT-DEFECT-09: waits for Q3.
- CHECKOUT-08, replacing an address that the shopper typed or saved, with CHECKOUT-DEFECT-06: waits for Q4.
- CHECKOUT-09: blocked by Q1.
- CHECKOUT-10, the wording and the step to return to: waits for Q5. TC-0124 only needs some error.
- CHECKOUT-12, a card that expires this month: waits for Q6.
- CHECKOUT-14, other instalment counts: waits for Q7. The choices offered on the page are not compared, because TC-0121 proves that each count works.
- CHECKOUT-17, what a repeated order should answer: waits for Q8. A double-click on Confirm is not tested apart, because TC-0125 checks the rule in the API.
- CHECKOUT-18, with CHECKOUT-DEFECT-04: blocked by Q2.
- The status code of a created order, pressing Confirm twice, and ordering an empty cart: wait for Q9, Q10 and Q11.
- Negative, the messages beside wrong payment fields: the requirements give only the rules, which TC-0121 checks.
- Edge, field lengths: no requirement yet.
- State, the back button, and changing the cart after the approval: no requirement yet.
- State, an expired session: LOGIN-10 covers the renewal, and no requirement covers checkout.
- Security, hostile text in names and addresses: no requirement yet.
- Security, another user's invoice: belongs to the account plan.
- Security, rate limits: none is documented.
- Failure, a slow or failing postcode lookup or payment check: the requirements do not say what the page shows.
- Compatibility: Firefox, WebKit and mobile size are left to a later smoke run over all pages.
- Performance: no limit is documented, and orders cannot be deleted.
