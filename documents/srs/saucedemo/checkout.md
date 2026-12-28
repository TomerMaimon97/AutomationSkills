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
| CHECKOUT-06 | *Inferred:* an order cannot be finished with an empty cart, because there is nothing to buy. | `/cart.html` to `/checkout-complete.html`; the shop breaks it, see SAUCECHECKOUT-DEFECT-01 | Medium | Partly | Q1 |

## Contradictions

None found.

## Questions

- **Q1** (CHECKOUT-06): at which step should an empty cart be stopped, and with what message?
- **Q2** (CHECKOUT-01): should a field that holds only spaces count as empty? The shop accepts it.
- **Q3** (CHECKOUT-03): what is the tax rate and how is it rounded? $3.20 on $39.98 fits 8%, but no rate is stated.

## Known defects

The prefix differs from the page's requirement IDs, because Toolshop already uses `CHECKOUT-DEFECT`.

- **SAUCECHECKOUT-DEFECT-01** (CHECKOUT-06, found on prod on 2026-12-28): an order can be finished with an empty cart. To reproduce it, sign in as `standard_user`, open the empty cart, press Checkout, fill in the three details, press Continue and then Finish. The overview shows a total of $0.00 and the shop thanks the user for the order.

## Not covered

- Choosing how to pay or ship. Both are fixed.
- The format and length of the names and the postal code.
- An order number or history, and the PDF offered on the confirmation page.
- What happens if the order is sent twice, or when the site is slow or offline.
