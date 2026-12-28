# Checkout test plan

Requirements: [checkout.md](../../srs/saucedemo/checkout.md)

| Test case | Test | Requirements | Kind | Level | Environments | prod_safe | Smoke | Expected result |
|---|---|---|---|---|---|---|---|---|
| TC-0273 | `test_order_adds_up_and_empties_the_cart` | CHECKOUT-02, CHECKOUT-03, CHECKOUT-04 | Happy path | UI | prod | yes | yes | The overview lists the two chosen products, the item total is the sum of their prices, and the total is the item total plus the tax shown. Finishing shows the thank-you message, and the cart is empty |
| TC-0274 | `test_missing_customer_detail_is_named` | CHECKOUT-01 | Negative | UI | prod | yes | no | With the first name, last name or postal code left empty, the page stays `/checkout-step-one.html` and its message names that field |
| TC-0275 | `test_empty_cart_cannot_be_ordered` | CHECKOUT-06 | Negative, Edge | UI | prod | yes | no | With an empty cart, going through checkout does not end with the thank-you message. **Known defect SAUCECHECKOUT-DEFECT-01:** the shop confirms an order for $0.00 |

## Test data

- **Sign-in:** `standard_user`, as in the [login plan](login.md).
- **Products** (TC-0273): two with different prices, read from the product list. Calculate the sums with `Decimal`, not with floating-point numbers.
- **Customer details:** made-up names and postal code. The shop does not store orders, so nothing is left behind.
- **Empty cart** (TC-0275): follow the steps of the defect. After pressing Finish, first wait until the overview has gone. Then wrap only the check that the thank-you message is not shown. Without the wait, the check could pass too early and report the defect as fixed.

## Not planned

- CHECKOUT-01, fields that hold only spaces: waits for Q2.
- CHECKOUT-03, the tax rate and rounding: waits for Q3.
- CHECKOUT-05, cancelling keeps the cart: left out to keep the set small; TC-0272 checks that the cart is kept in general.
- CHECKOUT-06, where and how an empty cart is stopped: waits for Q1.
- State, sending the order twice: not covered by the requirements.
- Security, signed-out access: TC-0268. Hostile text in the details may not be sent to a public site.
- Failure: no requirement describes a slow or failing site.
- Accessibility and performance: see the [login plan](login.md).
- Compatibility: no separate tests. TC-0273 is the smoke test to run in other browsers.
