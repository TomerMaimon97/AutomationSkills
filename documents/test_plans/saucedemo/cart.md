# Cart test plan

Requirements: [cart.md](../../srs/saucedemo/cart.md)

| Test case | Test | Requirements | Kind | Level | Environments | prod_safe | Smoke | Expected result |
|---|---|---|---|---|---|---|---|---|
| TC-0272 | `test_cart_keeps_exactly_the_chosen_products` | CART-01, CART-02, CART-03, CART-04 | Happy path, State | UI | prod | yes | no | The cart lists the two added products, each with the price from the product list and a quantity of 1. After one is removed, the cart shows only the other and the number 1. This stays so after continuing to shop, reloading and opening the cart again |

## Test data

- **Sign-in:** `standard_user`, as in the [login plan](login.md).
- **Products:** two with different prices, with their names and prices read from the product list before adding them. The cart is kept in the browser and disappears with it.

## Not planned

- CART-05, the cart after logging out and in again: waits for Q1.
- Negative and Edge: the quantity cannot be edited. An empty cart is checked in TC-0275.
- Security, signed-out access: TC-0268. Another user's cart waits for Q1.
- Failure: no requirement describes a slow or failing site.
- Accessibility, compatibility and performance: see the [login plan](login.md).
