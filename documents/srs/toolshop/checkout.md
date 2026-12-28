# Checkout requirements

Source: the behaviour of the private copy's `/checkout` page, and the [API documentation](https://api.practicesoftwaretesting.com/api/documentation), API version 5.0. Analysed on 2026-12-28.

The page has four steps: cart, sign-in or guest, billing address, and payment. Quantity rules, totals and discount calculations are in `cart.md`.

## Requirements

| ID | Requirement | Source | Priority | State | Questions |
|---|---|---|---|---|---|
| CHECKOUT-01 | The cart step shows each product with its quantity, unit price and line total, then any discount and the total. | Cart step | High | Ready | |
| CHECKOUT-02 | A quantity outside the allowed range is corrected to the nearest allowed value, and going above the maximum also shows a message. | Cart step: 0 and -2 became 1, 100 became 99 | Medium | Partly | Q3 |
| CHECKOUT-03 | After the last product is removed, the page says that the cart is empty and offers no way to continue to checkout. | Cart step | Medium | Ready | |
| CHECKOUT-04 | A visitor can complete an order as a guest with an email address, first name and last name, without an account. | Sign-in step, `POST /invoices/guest` | High | Ready | |
| CHECKOUT-05 | The guest form names each missing field and a badly formed email address, and does not continue until they are corrected. | Sign-in step | High | Ready | |
| CHECKOUT-06 | Signing in during checkout keeps the cart and stays on the checkout page. | Sign-in step | High | Ready | |
| CHECKOUT-07 | The address step cannot be completed while a required field is empty: country, postcode, house number, street, city or state. | Address step (seen with all fields empty, and with only the house number empty) | High | Ready | |
| CHECKOUT-08 | Entering a country, postcode and house number fills in the street, city and state. | Address step, `GET /postcode-lookup` | Medium | Partly | Q4 |
| CHECKOUT-09 | An order is refused when its postcode or city does not belong to its country. | `POST /invoices/guest` returns 422 | High | Blocked | Q1 |
| CHECKOUT-10 | *Inferred:* when an order is refused, the page tells the shopper that no order was placed. Otherwise the shopper believes the payment went through. | Payment step | High | Partly | Q5 |
| CHECKOUT-11 | Bank transfer needs a bank name of letters and spaces, an account name of letters, digits, spaces, periods, apostrophes or hyphens, and an account number of digits only. | Payment step, `POST /payment/check` | High | Ready | |
| CHECKOUT-12 | Credit card needs a number written as `0000-0000-0000-0000`, a future expiry date as month/year, a CVV of 3 or 4 digits, and a card holder name without digits. | Payment step, `POST /payment/check` | High | Partly | Q6 |
| CHECKOUT-13 | Gift card needs a card number of exactly 16 letters or digits and a validation code of exactly 4. | Payment step, `POST /payment/check` | High | Ready | |
| CHECKOUT-14 | Buy now, pay later needs a choice of 3, 6, 9 or 12 monthly instalments. | Payment step | High | Partly | Q7 |
| CHECKOUT-15 | Cash on delivery needs no further payment details. | Payment step, `POST /payment/check` | High | Ready | |
| CHECKOUT-16 | A completed order shows its invoice number and empties the cart. | Confirmation, `POST /invoices/guest` and `POST /invoices` | High | Ready | |
| CHECKOUT-17 | *Inferred:* one cart produces at most one order, however often the shopper confirms. A second order charges the shopper twice. | Payment step | High | Partly | Q8 |
| CHECKOUT-18 | *Inferred:* an order is created only with payment details that passed the payment check. Otherwise the check protects nothing. | `POST /payment/check`, then `POST /invoices/guest` | High | Blocked | Q2 |
| CHECKOUT-19 | *Inferred:* after the payment details were approved, choosing another payment method needs a new approval before the page sends the order. The page has its own check, and an approval of other details says nothing about the new ones. | Payment step | High | Ready | |
| CHECKOUT-20 | *Inferred:* the invoice page never shows a full card number or a CVV. Anyone who sees the page could pay with them, and card industry rules forbid keeping the CVV. | Invoice page of a card order | High | Ready | |
| CHECKOUT-21 | *Inferred:* no checkout step has a serious or critical accessibility problem under WCAG 2.2, levels A and AA, and every control works with the keyboard. People who use a keyboard or a screen reader must be able to order. | Checkout page | High | Ready | |

## Contradictions

- **CHECKOUT-18**: the payment check refuses bad details, but the order call accepts the same details. An expired card with the number `1234` was refused by the first and ordered by the second. Blocked by Q2.
- The documentation gives status 200 for a created order, while the API returns 201. This blocks no requirement, because the rows above describe only what the shopper sees. Tests of the status code need an answer first (Q9).
- The documentation lists only status 200 for the payment check, while refused details return 422.

## Questions

- **Q1** (CHECKOUT-09): which cities count as belonging to a country? The private copy refused Amsterdam and Rotterdam for NL, Paris for FR, Berlin for DE and New York for US. It accepted the city that its own postcode lookup returned.
- **Q2** (CHECKOUT-18): must the order call check payment details again, or is the separate check meant to be enough?
- **Q3** (CHECKOUT-02): what should happen to a fraction such as 1.5? The API refuses it, but the page keeps it and shows a line total for it.
- **Q4** (CHECKOUT-08): may the lookup replace an address that the shopper typed or saved in their profile? It does so now.
- **Q5** (CHECKOUT-10): what should the page say when an order is refused, and which step should it return to?
- **Q6** (CHECKOUT-12): is a card valid until the end of its expiry month? On 28 December 2026, `12/2026` was refused.
- **Q7** (CHECKOUT-14): should the API refuse other instalment counts? It accepted 0 and 5.
- **Q8** (CHECKOUT-17): should a repeated confirmation return the first order or an error?
- **Q9**: is 200 or 201 the correct status for a created order?
- **Q10**: is it intended that Confirm must be pressed twice, first to check the payment and then to place the order?
- **Q11**: may an empty cart be ordered? The API created an order with a total of 0.
- **Q12**: should full card details be kept? The invoice page shows the whole card number and the CVV.

## Known defects

All were seen on the private copy on 2026-12-28. They are likely defects until the owner confirms them.

- **CHECKOUT-DEFECT-01** (CHECKOUT-17): double orders. At the payment step, press Confirm once, then double-click it after "Payment was successful". Two invoices are created for one cart. Sending the same cart twice to `POST /invoices/guest` does the same.
- **CHECKOUT-DEFECT-02** (CHECKOUT-10): a refused order looks successful. Enter an NL address with the city `Faketown`, choose cash on delivery and press Confirm twice. The order gets a 422, but the page still says "Payment was successful" and shows no error.
- **CHECKOUT-DEFECT-03** (CHECKOUT-18): the approval is not tied to the details. Get cash on delivery approved, switch to credit card, leave it empty and press Confirm. The page still shows the approval and sends the order, which fails with status 500.
- **CHECKOUT-DEFECT-04** (CHECKOUT-18): `POST /invoices/guest` creates an order for an expired card, a malformed gift card or 5 instalments.
- **CHECKOUT-DEFECT-05** (CHECKOUT-07): the house number is required but lost. It is missing from the order request and from the invoice page.
- **CHECKOUT-DEFECT-06** (CHECKOUT-08): a signed-in shopper's saved street is replaced by the lookup result when the address step loads.
- **CHECKOUT-DEFECT-07** (CHECKOUT-11 to CHECKOUT-14): Confirm is available while the payment fields are untouched. Pressing it shows only "Unknown error".
- **CHECKOUT-DEFECT-08**: the invoice page of a card order shows the full card number and CVV.
- **CHECKOUT-DEFECT-09** (CHECKOUT-02): enter 1.5 as a quantity. The line total becomes $18.02 for a $12.01 product, while the cart total does not change.
- **CHECKOUT-DEFECT-10**: the button that removes a product has no accessible name and is a link without a target, so keyboard and screen-reader users may not be able to use it. Found by reading the page's markup, not by testing with a screen reader.
- **CHECKOUT-DEFECT-11** (CHECKOUT-21): on the sign-in step, the "Sign in" and "Continue as Guest" tabs are not inside a proper tab list, so a screen reader may announce them wrongly. axe rules: `aria-required-children`, `aria-required-parent` and `listitem`.
- **CHECKOUT-DEFECT-12** (CHECKOUT-21): while the cart holds a product, the accessible name of the cart link in the header does not contain the text it shows. axe rule: `label-content-name-mismatch`. The language button in the header has the same problem, recorded as HOME-DEFECT-04.

## Not covered

- Field length limits. A 200-character street disables the button without a message, and the API allows 70.
- Whether guests can find or download their invoice later. The invoice calls need a sign-in.
- Whether an order confirmation email is sent.
- What the page shows when the postcode lookup, payment check or order call is slow or unavailable.
- Locked accounts and accounts with two-step sign-in during checkout.
- How long guest personal data is kept.
- Going back to an earlier step after the payment was approved, and changing the cart then.
- Refunds, cancellations and tax.
