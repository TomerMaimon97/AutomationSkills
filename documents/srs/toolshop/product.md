# Product requirements

Source: the Toolshop [API documentation](https://api.practicesoftwaretesting.com/api/documentation), API version 5.0, and the behaviour of the private copy (shop v6.0.0 and its API). Analysed on 2026-12-28.

The product page shows one product and lets the visitor add it to the cart. Rental products use the same page; their own rules are in `rentals.md`. "Documentation" in the table means the API documentation, and "seen" means observed on the private copy.

## Requirements

| ID | Requirement | Source | Priority | State | Questions |
|---|---|---|---|---|---|
| PRODUCT-01 | The page shows the name, description, category, brand, price and CO₂ rating that the API returns for the product. | `GET /products/{productId}`; seen | High | Ready | |
| PRODUCT-02 | The specifications list every specification of the product with its value and unit. | `GET /products/{productId}/specs`; seen | Medium | Ready | |
| PRODUCT-03 | An eco-friendly product has an ECO badge, and other products have none. | Seen: Wood Saw, Combination Pliers | Low | Ready | |
| PRODUCT-04 | A product that is out of stock says so, and its quantity and Add to cart controls are disabled. | Seen: Long Nose Pliers | High | Ready | |
| PRODUCT-05 | The quantity starts at 1 and cannot go below 1. A lower or empty value becomes 1. | Seen: Combination Pliers | Medium | Ready | |
| PRODUCT-06 | The quantity cannot go above 99. A higher value becomes 99, with a message about the limit. | Seen: Pliers, Combination Pliers | Medium | Ready | |
| PRODUCT-07 | Adding to the cart puts the chosen quantity in the cart, confirms it and updates the cart count in the header. | `POST /carts/{id}`; seen | High | Ready | |
| PRODUCT-08 | Adding a product that is already in the cart increases its quantity by the full amount chosen. | Seen: 99 and then 1 gives 100 | High | Blocked | Q1 |
| PRODUCT-09 | A customer can order at most 99 of one product. | Seen: message on the product page | High | Blocked | Q1 |
| PRODUCT-10 | The cart API accepts a product that is out of stock. | Seen: `POST /carts/{id}` answers 200 | High | Blocked | Q2 |
| PRODUCT-11 | *Inferred:* a product that is out of stock cannot get into a cart by any route, because the page prevents it. | Seen: Long Nose Pliers | High | Blocked | Q2 |
| PRODUCT-12 | *Inferred:* the header count always equals the quantity in the cart, also after a double click on Add to cart. | Seen: product page and `GET /carts/{cartId}` | High | Partly | Q4 |
| PRODUCT-13 | A signed-out visitor who adds a favourite is told that it is not allowed, and nothing is saved. | Documentation: `POST /favorites` needs a signed-in user; seen: 401 | Medium | Ready | |
| PRODUCT-14 | Related products show the other products of the same category, without the product itself, and each opens its own page. | `GET /products/{productId}/related`; seen: Claw Hammer | Low | Ready | |
| PRODUCT-15 | Asking for the related products of an unknown product gives 404. | Documentation: `GET /products/{productId}/related` | Low | Blocked | Q3 |
| PRODUCT-16 | Asking for the related products of an unknown product gives 500. | Seen: `GET /products/nope/related` | Low | Blocked | Q3 |

## Contradictions

- **PRODUCT-08 and PRODUCT-09**: the page says that at most 99 can be ordered, but the limit applies to each addition and not to the cart. Adding 99 and then 1 leaves 100 in the cart. Both are blocked by Q1.
- **PRODUCT-10 and PRODUCT-11**: the page refuses a product that is out of stock, but the API adds it. The documentation does not mention stock. Both are blocked by Q2.
- **PRODUCT-15 and PRODUCT-16**: the documentation promises 404, but the API gives 500. Both are blocked by Q3.

## Questions

- **Q1** (PRODUCT-08, PRODUCT-09, blocking): is the limit of 99 per addition or per cart? If it is per cart, what happens to an addition that goes over it?
- **Q2** (PRODUCT-10, PRODUCT-11, blocking): should the API refuse a product that is out of stock, and with which answer?
- **Q3** (PRODUCT-15, PRODUCT-16, blocking): is the documented 404 the intended answer? The private copy runs in local mode, so the error details it returns may not appear elsewhere.
- **Q4** (PRODUCT-12): should a double click on Add to cart add one or two?
- **Q5**: what should the page show for an unknown product? `/product/nope` shows only an empty "Related products" heading, with no message.
- **Q6**: what should the visitor see when adding to the cart fails? With a simulated 500 answer, no message was visible after 2.5 seconds.
- **Q7**: should a product with no related products still show the heading? Wood Saw does, with nothing under it.
- **Q8**: what does a location offer change? The product data marks some products with `is_location_offer`, but the page does not mention it.
- **Q9**: should a decimal quantity be rounded or refused? 1.5 becomes 1 without a message.

## Known defects

- **PRODUCT-DEFECT-01** (PRODUCT-12, found on preprod on 2026-12-28): a double click on the first addition creates two carts and splits the products between them. To reproduce it, open a product in a new session and double-click Add to cart. The header shows 2, also after a reload, but the cart that the shop keeps holds 1.
- **PRODUCT-DEFECT-02** (PRODUCT-16, found on preprod on 2026-12-28): `GET /products/nope/related` answers 500 and includes internal file paths and a stack trace.

## Not covered

- Favourites when signed in, which need an account.
- Comparing products.
- Whether the price can change between adding a product and paying.
- How many are in stock: the API only says whether there is stock.
- What the page shows while it is slow or when the product fails to load.
- How long a guest cart is kept.
