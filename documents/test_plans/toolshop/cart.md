# Cart test plan

Requirements: [cart.md](../../srs/toolshop/cart.md)

What the shopper sees of the cart is in the [checkout plan](checkout.md). Staging has no cart calls, so nothing here runs there.

| Test case | Test | Requirements | Kind | Level | Environments | prod_safe | Smoke | Expected result |
|---|---|---|---|---|---|---|---|---|
| TC-0100 | `test_new_cart_is_empty` | CART-01 | Happy path | API | preprod, prod | yes | yes | 201 with an ID. Reading that cart gets 200 and no items. A second cart gets another ID |
| TC-0101 | `test_adding_a_product_again_raises_its_quantity` | CART-02 | Happy path, State | API | preprod, prod | yes | no | Adding 2, then 3 of one product and 1 of another gives two lines, with the quantities 5 and 1 |
| TC-0102 | `test_changing_a_quantity_replaces_it` | CART-03 | Happy path, Edge | API | preprod, prod | yes | no | A line of 5 becomes exactly the new quantity, for 1 and for 99 |
| TC-0103 | `test_invalid_quantity_is_refused` | CART-04 | Negative, Edge | API | preprod, prod | yes | no | Missing, text, 1.5, 0 and -1 each get 422 with an error for `quantity`, both when adding and when changing. The line keeps its quantity |
| TC-0104 | `test_unknown_product_is_refused` | CART-07 | Negative | API | preprod, prod | yes | no | 422 with an error for `product_id`, both when adding and when changing. The cart stays as it was |
| TC-0105 | `test_removing_a_product_leaves_the_others` | CART-08 | Happy path | API | preprod, prod | yes | no | 204. Only the other product is left, with its quantity unchanged |
| TC-0106 | `test_deleted_cart_cannot_be_used` | CART-11 | State, Negative | API | preprod, prod | yes | no | After the cart is deleted with 204, reading it, adding to it and deleting it again each get 404 |
| TC-0107 | `test_only_a_mixed_cart_gets_the_rental_discount` | CART-13 | Happy path, Edge | API | preprod, prod | yes | no | `additional_discount_percentage` is 15 for a rental with another product, and empty for two rentals and for two other products |
| TC-0108 | `test_rental_discount_ends_when_the_mix_ends` | CART-14 | State | API | preprod, prod | yes | no | The cart first has 15%. The discount is empty after the rental is removed, and also after the other product is removed instead |
| TC-0109 | `test_order_total_follows_the_discounts` | CART-12, CART-13, CART-15 | Happy path, Edge | API | preprod | no | no | The order's subtotal, discounts and total match the amounts worked out for each basket in the table below |
| TC-0110 | `test_location_discount_applies_to_each_unit_price` | CART-16, CART-17 | Happy path | API | preprod, prod | yes | no | With a location, every line has a discount rate, and its discounted price is the unit price less that rate, rounded to cents. The same products in a cart without a location have neither |
| TC-0111 | `test_location_that_is_not_a_number_is_refused` | CART-19 | Negative | API | preprod | no | no | `POST /carts` with text as `lat` and `lng` gets 422. **Known defect CART-DEFECT-03:** it gets 500 |
| TC-0112 | `test_order_total_with_a_location_discount` | CART-12, CART-16, CART-17, CART-18 | Edge | API | preprod | no | no | Three of one product cost three times the rounded unit price. With a rental and another product, the 15% is taken from the already reduced subtotal |

## Baskets for the order totals

One row is one parametrised case. The subtotal is always the sum of quantity times unit price.

| Basket | Test | Expected discount |
|---|---|---|
| 2 of one ordinary product, 3 of another | TC-0109 | None |
| 1 rental, 2 of an ordinary product | TC-0109 | 15% of the subtotal |
| 1 each of two eco-friendly products | TC-0109 | 5% of the subtotal |
| 1 eco-friendly product, 1 ordinary product: exactly half | TC-0109 | None |
| 2 of an eco-friendly product, 1 ordinary product: just over half | TC-0109 | 5% of the subtotal |
| 1 rental, 2 of an eco-friendly product | TC-0109 | 15% of the subtotal, then 5% of what is left |
| 3 of a product whose price shows the rounding, with a location | TC-0112 | Location rate on the unit price |
| 1 rental, 2 of an ordinary product, with a location | TC-0112 | Location rate on each unit price, then 15% of that subtotal |

"Ordinary" means neither a rental nor eco-friendly.

## Test data

- **Own cart:** every test creates one with `POST /carts`. No sign-in is needed. The tests that check a refusal add a line first, so that they can prove it did not change.
- **Products:** read from `GET /products` and chosen by `is_rental`, `is_eco_friendly` and `in_stock`, never by ID. IDs differ between environments. Rentals come from `GET /products?is_rental=true`.
- **Expected amounts:** worked out with `Decimal` from the prices that the API returns. Only the discounted unit price is rounded before the sum. Order amounts are not rounded by the API (Q7), so each must be less than half a cent away from the exact amount.
- **Rounding** (TC-0112): choose a product for which three times the rounded price differs from the rounded sum. Otherwise the case proves nothing.
- **Location:** Amsterdam, 52.37 and 4.9. The tests take the rate from the cart's lines and require it to be above 0, because no rule for the rates is documented (Q3).
- **Unknown product:** a well-formed ID that no product has.
- **Orders** (TC-0109, TC-0112): `POST /invoices/guest` with cash on delivery, a made-up `example.com` guest, and the address that `GET /postcode-lookup` returns for its country and postcode. Other cities may be refused. Orders cannot be deleted and lower the stock, so quantities stay small.

## Not planned

- CART-05 and CART-06, with CART-DEFECT-01: blocked by Q1. TC-0102 uses 99, which is allowed under either answer.
- CART-09 and CART-10, with CART-DEFECT-02: blocked by Q2.
- CART-16, which area gets which rate: waits for Q3. Whether only marked products get it waits for Q4.
- Edge, out-of-stock products: waits for Q5.
- Security, another visitor's cart: waits for Q6. Knowing the ID is enough now, and no requirement says otherwise.
- Security, hostile text in the product or cart ID: no requirement yet. The contract tests send unusual values.
- State, two changes at the same moment: no requirement describes them.
- Failure, slow or broken answers: they concern the page, not these rules. See the checkout plan.
- Accessibility and compatibility: these tests have no page. See the checkout plan.
- Performance: no limit is documented.
