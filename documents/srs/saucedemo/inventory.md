# Inventory requirements

Source: the behaviour of the live practice shop. It has no written specification and shows no version. Analysed on 2026-12-28.

The inventory page is the product list shown after signing in.

## Requirements

| ID | Requirement | Source | Priority | State | Questions |
|---|---|---|---|---|---|
| INVENTORY-01 | The list opens sorted by name from A to Z. | `/inventory.html` | Low | Ready | |
| INVENTORY-02 | The products can be sorted by name, from A to Z or from Z to A. | `/inventory.html` | Medium | Ready | |
| INVENTORY-03 | The products can be sorted by price, from low to high or from high to low. | `/inventory.html` | Medium | Partly | Q1 |
| INVENTORY-04 | Adding a product raises the number on the cart by one and turns its button into a remove button. | `/inventory.html` | High | Ready | |
| INVENTORY-05 | Removing a product from the list lowers the number on the cart by one. | `/inventory.html` | Medium | Ready | |
| INVENTORY-06 | Opening a product shows the same name and price as the list. | `/inventory-item.html` | Medium | Ready | |

## Contradictions

None found.

## Questions

- **Q1** (INVENTORY-03): in which order should products with the same price appear? The two at $15.99 were in name order in both directions, but no rule is stated.

## Not covered

- Stock levels and products that are sold out.
- Whether the chosen sort order is kept after leaving the page.
- What the page shows when it is slow or offline.
