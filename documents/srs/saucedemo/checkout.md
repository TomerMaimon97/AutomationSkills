# Checkout requirements

Source: the behaviour of the live practice shop. It has no written specification and shows no version. Analysed on 2026-12-28.

Checkout has three pages: customer details, an overview and a confirmation.

## Requirements

| ID | Requirement | Source | Priority | State | Questions |
|---|---|---|---|---|---|
| CHECKOUT-01 | First name, last name and postal code are required. Leaving one empty keeps the user on the page with a message naming it. | `/checkout-step-one.html` | High | Partly | Q2 |
| CHECKOUT-02 | The overview lists the products in the cart, and its item total is the sum of their prices. | `/checkout-step-two.html` | High | Ready | |
| CHECKOUT-03 | The total on the overview is the item total plus the tax shown. | `/checkout-step-two.html` | High | Partly | Q3 |
| CHECKOUT-04 | Finishing the order shows a thank-you message and empties the cart. | `/checkout-complete.html` | High | Ready | |
| CHECKOUT-05 | Cancelling on the details page or the overview keeps the cart. | `/checkout-step-one.html`, `/checkout-step-two.html` | Medium | Ready | |
| CHECKOUT-06 | An order can be finished with an empty cart, for a total of $0.00. | `/cart.html` to `/checkout-complete.html` | Medium | Blocked | Q1 |

## Contradictions

None found.

## Questions

- **Q1** (CHECKOUT-06): should checkout be refused when the cart is empty? The shop accepts it and confirms an order for nothing, which looks like a defect.
- **Q2** (CHECKOUT-01): should a field that holds only spaces count as empty? The shop accepts it.
- **Q3** (CHECKOUT-03): what is the tax rate and how is it rounded? $3.20 on $39.98 fits 8%, but no rate is stated.

## Not covered

- Choosing how to pay or ship. Both are fixed.
- The format and length of the names and the postal code.
- An order number or history, and the PDF offered on the confirmation page.
- What happens if the order is sent twice, or when the site is slow or offline.
