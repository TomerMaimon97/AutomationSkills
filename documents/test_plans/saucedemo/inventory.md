# Inventory test plan

Requirements: [inventory.md](../../srs/saucedemo/inventory.md)

| Test case | Test | Requirements | Kind | Level | Environments | prod_safe | Smoke | Expected result |
|---|---|---|---|---|---|---|---|---|
| TC-0270 | `test_products_can_be_sorted` | INVENTORY-01, INVENTORY-02, INVENTORY-03 | Happy path | UI | prod | yes | no | The list opens with the names from A to Z. Each of the four choices then puts the names or prices in the chosen order and keeps the same products |
| TC-0271 | `test_cart_number_follows_added_and_removed_products` | INVENTORY-04, INVENTORY-05 | Happy path, State | UI | prod | yes | no | Adding two products shows 1 and then 2, and their buttons become remove buttons. Removing one shows 1 and brings its add button back |

## Test data

- **Sign-in:** each test signs in as `standard_user` in its own browser context. See the [login plan](login.md) for the password.
- **Sorting** (TC-0270): read the names and prices from the page and compare them with the same values sorted by the test. Choose A to Z last, or the choice proves nothing: the list already opens that way. Compare prices as numbers, and only the prices, because Q1 leaves the order of equal prices open.
- **Cart** (TC-0271): the first two products on the list. The cart is kept in the browser and disappears with it.

## Not planned

- INVENTORY-03, the order of products with the same price: waits for Q1.
- INVENTORY-06, the product's own page: left out to keep the set small. TC-0272 and TC-0273 already compare names and prices on other pages.
- Negative and Edge: the page has no input field, and stock is not covered by the requirements.
- State, whether the sort order is kept: not covered by the requirements.
- Security, signed-out access: TC-0268.
- Failure: no requirement describes a slow or failing site.
- Accessibility, compatibility and performance: see the [login plan](login.md).
