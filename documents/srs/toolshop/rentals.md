# Rentals requirements

Source: the Toolshop [API documentation](https://api.practicesoftwaretesting.com/api/documentation), API version 5.0, and the behaviour of the private copy (shop v6.0.0 and its API). Analysed on 2026-12-28.

The rentals page, `/rentals`, lists equipment that is rented by the hour. Choosing one opens the product page with a duration instead of a quantity. "Documentation" in the table means the API documentation, and "seen" means observed on the private copy.

## Requirements

| ID | Requirement | Source | Priority | State | Questions |
|---|---|---|---|---|---|
| RENTALS-01 | The page lists every rental product, with its name, picture and description, and no products for sale. | Documentation: `is_rental` on `/products`; seen | High | Ready | |
| RENTALS-02 | Choosing a rental opens its product page. | Seen: Excavator | High | Ready | |
| RENTALS-03 | The product page of a rental shows the price per hour, and the total is that price times the chosen hours. | Seen: Excavator, 3 hours at $136.50 gives $409.50 | High | Ready | |
| RENTALS-04 | The duration can be set from 1 to 10 whole hours and starts at 1. | Seen: Excavator | Medium | Ready | |
| RENTALS-05 | Adding a rental puts the chosen number of hours in the cart as its quantity. | Seen: Excavator, `POST /carts/{id}` | High | Ready | |
| RENTALS-06 | A rental lasts at most 10 hours. | Seen: duration slider | High | Blocked | Q1 |
| RENTALS-07 | A cart can hold more than 10 hours of one rental. | Seen: 3 and then 10 hours gives 13; the API accepts 11 at once | High | Blocked | Q1 |

## Contradictions

- **RENTALS-06 and RENTALS-07**: the slider stops at 10 hours, but adding the rental again, or using the API, goes over it. Both are blocked by Q1.

## Questions

- **Q1** (RENTALS-06, RENTALS-07, blocking): is 10 hours the limit for a whole rental or only for one addition?
- **Q2**: can a rental be out of stock? The API gives `in_stock: false` for the excavator, yet the shop lets the visitor add it.
- **Q3**: should the rentals page show prices? It shows none, so the visitor must open each rental.

## Not covered

- When a rental starts and ends, and whether the same machine can be rented twice for the same time.
- Deposits, cancellation, late return and who may rent.
- What the page shows when there are no rentals, or when the list is slow or fails to load.
- Opening a rental with the keyboard only.
