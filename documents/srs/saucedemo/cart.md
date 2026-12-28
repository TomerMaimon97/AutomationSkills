# Cart requirements

Source: the behaviour of the live practice shop. It has no written specification and shows no version. Analysed on 2026-12-28.

## Requirements

| ID | Requirement | Source | Priority | State | Questions |
|---|---|---|---|---|---|
| CART-01 | The cart lists exactly the products that were added, each with its price and a quantity of 1. | `/cart.html` | High | Ready | |
| CART-02 | Removing a product takes it off the list and lowers the number on the cart by one. | `/cart.html` | High | Ready | |
| CART-03 | Continuing to shop returns to the product list and keeps the cart. | `/cart.html` | Medium | Ready | |
| CART-04 | The cart is kept when the page is reloaded. | `/inventory.html`, reloaded with two products in the cart | Medium | Ready | |
| CART-05 | After logging out and in again in the same browser, the cart still holds its products. | Menu on the product page, then the sign-in page | Medium | Partly | Q1 |

## Contradictions

None found.

## Questions

- **Q1** (CART-05): should the cart belong to the user or to the browser? If it belongs to the browser, the next user on a shared computer would see it. Only the same user was tried.

## Not covered

- Buying more than one of a product. The quantity cannot be edited.
- How long a cart is kept, and whether it follows the user to another device.
- What the page shows when it is slow or offline.
