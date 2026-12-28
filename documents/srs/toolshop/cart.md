# Cart requirements

Source: the [API documentation](https://api.practicesoftwaretesting.com/api/documentation), API version 5.0, and the behaviour of the private copy. Analysed on 2026-12-28.

This file covers the cart API resource and the price calculations. What the shopper sees and does is in `checkout.md`. "Seen" means observed on the private copy, not promised by the documentation.

## Requirements

| ID | Requirement | Source | Priority | State | Questions |
|---|---|---|---|---|---|
| CART-01 | Creating a cart returns status 201 and the ID of a cart with no items. | API documentation and seen: `POST /carts`, `GET /carts/{id}` | High | Ready | |
| CART-02 | Adding a product that is already in the cart raises the quantity of its existing line instead of creating a second line. | Seen: `POST /carts/{id}` | High | Ready | |
| CART-03 | Changing a quantity replaces the old quantity of that line. | Seen: `PUT /carts/{id}/product/quantity` | High | Ready | |
| CART-04 | A quantity that is missing, not a whole number, or below 1 is refused with status 422, both when adding and when changing. | Seen: both quantity calls | High | Ready | |
| CART-05 | A cart holds at most 99 of one product. | Shop message on `/checkout`; both quantity calls refuse 100 | Medium | Blocked | Q1 |
| CART-06 | Adding to an existing line can take it above 99, because the limit applies to each request. | Seen: `POST /carts/{id}` with 1, then 99, gives a line of 100 | Medium | Blocked | Q1 |
| CART-07 | A product ID that does not exist is refused with status 422 when adding or changing a quantity. | Seen: both quantity calls | Medium | Ready | |
| CART-08 | Removing a product deletes its line and leaves the other lines unchanged. | Seen: `DELETE /carts/{id}/product/{productId}` | High | Ready | |
| CART-09 | Changing the quantity of an existing product that is not in the cart returns status 404. | API documentation: `PUT /carts/{cartId}/product/quantity` | Medium | Blocked | Q2 |
| CART-10 | Changing the quantity of an existing product that is not in the cart returns status 200 and changes nothing. | Seen: the same call | Medium | Blocked | Q2 |
| CART-11 | After a cart is deleted, reading it, adding to it or deleting it again returns status 404. | Seen: `DELETE`, `GET` and `POST` on `/carts/{id}` | Medium | Ready | |
| CART-12 | The subtotal is the sum of quantity times unit price over all lines, using the discounted unit price where there is one. | Seen: `POST /invoices/guest`, cart step | High | Ready | |
| CART-13 | A cart with at least one rental and at least one non-rental product gets 15% off the subtotal. | Seen: `GET /carts/{id}`, field `additional_discount_percentage` | High | Ready | |
| CART-14 | The 15% discount disappears when the cart no longer holds both kinds of product. | Seen: rental removed, then `GET /carts/{id}` | High | Ready | |
| CART-15 | A cart in which more than half of the items, counted by quantity, are eco-friendly gets 5% off. It is taken after the 15% discount of CART-13, when both apply. | Seen: `POST /invoices/guest`, cart step; the order code of the private copy | High | Ready | |
| CART-16 | A cart created with a location gets the discount rate of that location on each unit price. | Seen: `POST /carts` with `lat` and `lng` | High | Partly | Q3, Q4 |
| CART-17 | A location-discounted unit price is rounded to whole cents before it is multiplied by the quantity. | Seen: 48.41 less 20% is 38.73, and three cost 116.19 | High | Ready | |
| CART-18 | When a location discount and the 15% discount both apply, the 15% is taken from the already reduced subtotal. | Seen: subtotal 344.20, total 292.57 | High | Ready | |
| CART-19 | *Inferred:* creating a cart with a location that is not a pair of numbers is refused with status 422. Bad input is the caller's mistake, so a server error is never the right answer. | `POST /carts` with text as `lat` and `lng`; the API documentation lists 422 | Medium | Ready | |

## Contradictions

- **CART-05 and CART-06**: the shop says at most 99 of a product can be ordered, but repeated adding passes that limit. Both are blocked by Q1.
- **CART-09 and CART-10**: the documentation lists status 404, but the API reports success and does nothing. Both are blocked by Q2.

## Questions

- **Q1** (CART-05, CART-06): is 99 the limit for a line or for one request? If for a line, should an addition that passes it be refused or reduced to 99?
- **Q2** (CART-09, CART-10): what should happen when the product is not in the cart? Removing such a product has the same mismatch: 404 is documented, 204 was seen.
- **Q3** (CART-16): which areas get which rate? Seen at city coordinates: London 25%, Amsterdam 20%, Tokyo 15%, Mumbai 10%; New York, Paris, Sydney and Rio 0%. No rule is documented, nor are the location fields.
- **Q4** (CART-16): should the location discount apply only to products marked `is_location_offer`? It was applied to every product tried, marked or not.
- **Q5**: may an out-of-stock product be added? Long Nose Pliers (`in_stock` false) was added and ordered through the API.
- **Q6**: who may read or change a cart? No sign-in is needed, so knowing the ID is enough. The documentation still lists status 401 for the delete calls.
- **Q7**: should amounts in API responses be rounded to cents? Creating an order returned a total of 126.23349999999999.

## Known defects

- **CART-DEFECT-01** (CART-05): likely defect. Add 1 of a product, then 99 more. Both calls succeed and the line holds 100.
- **CART-DEFECT-02** (CART-10): likely defect. Change the quantity of a product that is not in the cart. The API answers "item added or updated", but the cart is unchanged.
- **CART-DEFECT-03** (CART-16): `POST /carts` with text as `lat` and `lng` returns status 500 instead of a validation error.

## Not covered

- The documentation describes the cart response as an ID only. Items, prices and discount fields are undocumented.
- The cart response shows neither totals nor the eco discount, so those can only be checked in the cart step or on the order.
- How long an unused cart is kept, and how many different products it may hold.
- What happens to a cart when a product's price changes or the product is withdrawn.
- Two changes to the same cart at the same moment.
