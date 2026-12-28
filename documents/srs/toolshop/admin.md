# Admin requirements

Source: the Toolshop [API documentation](https://api.practicesoftwaretesting.com/api/documentation), API version 5.0, and the behaviour of the private copy (shop and API). Analysed on 2026-12-28.

The admin area holds the dashboard, the reports, and the screens for brands, categories, products, orders, users and messages. In the table, "documentation" means the API documentation and "seen" means observed on the private copy.

## Requirements

| ID | Requirement | Source | Priority | State | Questions |
|---|---|---|---|---|---|
| ADMIN-01 | A signed-out visitor who opens an admin page is sent to the sign-in page. | Seen: `/admin/dashboard` and the other ten admin pages | High | Ready | |
| ADMIN-02 | A signed-in customer who opens an admin page does not see it. | Seen: `/admin/dashboard`, `/admin/brands`, `/admin/users`, `/admin/orders`, `/admin/messages`, `/admin/reports/statistics` | High | Partly | Q5 |
| ADMIN-03 | After signing in, an admin lands on the dashboard, which shows sales over the years and the latest orders. | Seen: `/admin/dashboard` | Medium | Ready | |
| ADMIN-04 | Each report is given only to an admin: a signed-out request gets 401 and a customer gets 403. | Documentation and seen: the seven `GET /reports/...` calls | High | Ready | |
| ADMIN-05 | The sales report by year gives the total sales of each year. | Documentation: `GET /reports/total-sales-of-years` | Medium | Blocked | Q3 |
| ADMIN-06 | The best-selling categories report gives the ten categories that earned the most, with the amount for each. | Documentation and seen: `GET /reports/top10-best-selling-categories` | Medium | Blocked | Q3 |
| ADMIN-07 | Only an admin can delete a brand, category or product: a signed-out request gets 401 and a customer gets 403. | Documentation and seen: `DELETE /brands/{id}`, `/categories/{id}`, `/products/{id}` | High | Ready | |
| ADMIN-08 | A brand or category that a product still uses cannot be deleted: the request gets 409 and the record stays. | Documentation and seen: `DELETE /brands/{id}`, `/categories/{id}` | High | Ready | |
| ADMIN-09 | *Inferred:* only an admin can create or change a brand, category or product: a signed-out request gets 401 and a customer gets 403. The screens for it are in the admin area, and deleting the same records needs an admin and gives these answers. | Admin screens; documentation of the delete calls | High | Ready | |
| ADMIN-10 | Removed: it described ADMIN-DEFECT-02. ADMIN-09 holds the correct behaviour. | | High | Removed | |
| ADMIN-11 | A new brand or category whose slug is already taken by another of its kind is refused with 409 and a message about the slug. | Documentation and seen: `POST /brands`, `POST /categories` | Medium | Ready | |
| ADMIN-12 | Only an admin can list or search the customers: a signed-out request gets 401 and a customer gets 403. The search is *inferred*: it returns the same personal details as the list. | Seen: `GET /users`; the search `GET /users/search` breaks it, see ADMIN-DEFECT-01 | High | Ready | |
| ADMIN-13 | Removed: it described ADMIN-DEFECT-01. ADMIN-12 holds the correct behaviour. | | High | Removed | |
| ADMIN-14 | A customer cannot change another customer's account and gets 403, while an admin can change it. | Seen: `PUT` and `PATCH /users/{id}` | High | Ready | |
| ADMIN-15 | Only an admin can delete an account: a signed-out request gets 401 and a customer gets 403. | Documentation and seen: `DELETE /users/{id}` | High | Ready | |
| ADMIN-16 | The order list gives an admin the orders of every customer and gives a customer only their own. | Documentation and seen: `GET /invoices` | High | Ready | |
| ADMIN-17 | An admin can set an order to awaiting fulfilment, on hold, awaiting shipment, shipped or completed. | Documentation: `PUT /invoices/{id}/status`; seen: the choices on the order page | High | Partly | Q4, Q6 |
| ADMIN-18 | An admin can set a contact message to new, in progress or resolved. | Documentation: `PUT /messages/{id}/status` | Medium | Partly | Q4, Q7 |
| ADMIN-19 | *Inferred:* a product with a negative price is refused with 422, because a price below zero would pay the customer to buy. | Documentation of `POST /products` lists 422 for invalid data | High | Ready | |
| ADMIN-20 | When an admin deletes an account that does not exist, the answer is 404 and names nothing internal. | Documentation: `DELETE /users/{id}` lists 404; seen: products answer 404 | Medium | Ready | |

## Contradictions

- **What counts as a sale** (blocks ADMIN-05 and ADMIN-06): with 207 orders dated 2022 to 2026, all of them awaiting fulfilment, the reports by year, country and month show no sales. The category report shows thousands earned from the same orders.
- **Number of years** (also ADMIN-05): the documentation describes `years` as the number of years, with 1 as the default. The default returned two years and a value of 5 returned six.
- **Message statuses** (leaves part of ADMIN-18 open): the text of the documentation gives three statuses, while its list of allowed values also has on hold.

## Questions

- **Q1** (ADMIN-09): settled on 2026-12-28. Creating and changing need an admin; open access is ADMIN-DEFECT-02.
- **Q2** (ADMIN-12): settled on 2026-12-28. The search is for admins only; open access is ADMIN-DEFECT-01.
- **Q3** (ADMIN-05, ADMIN-06): which order statuses count as sales, and should every report use the same rule? Counting only completed orders would explain the empty reports, but it is not documented. How many years should `years` return?
- **Q4** (ADMIN-17, ADMIN-18): may a customer set the status of their own order or message? The documentation asks only for a sign-in. It was not tried, because orders and messages cannot be deleted afterwards.
- **Q5** (ADMIN-02): what should a signed-in customer see? They are sent to the sign-in page, with no sign that access was refused.
- **Q6** (ADMIN-17): may an order move between any two statuses, for example from completed back to on hold? Is the 5 to 50 character status message optional?
- **Q7** (ADMIN-18): is on hold a valid message status?
- **Q8** (ADMIN-19): is a price of zero allowed? A negative one is not, see ADMIN-DEFECT-03.
- **Q9**: can a customer who has orders be deleted, and what happens to those orders? The documentation lists a 409 without giving its cause.
- **Q10**: should the shop ask before it deletes a record? One click on delete removed a brand at once.
- **Q11** (ADMIN-20): settled on 2026-12-28. The answer must be 404; the 500 is ADMIN-DEFECT-04.

## Known defects

- **ADMIN-DEFECT-01** (ADMIN-12, found on preprod on 2026-12-28): any customer can search all customers' personal details. To reproduce it, register customers A and B, sign in as A and call `GET /users/search?q=` with B's last name. The answer is 200 with B's email, phone, address and date of birth, instead of 403.
- **ADMIN-DEFECT-02** (ADMIN-09, found on preprod on 2026-12-28): anyone can create and change the catalogue without signing in. To reproduce it, send `POST /brands` with a new name and slug and no token, then `PUT` or `PATCH` to `/brands/{id}` with another name. Both succeed instead of getting 401. `/categories` and `/products` do the same, so a visitor can change a price.
- **ADMIN-DEFECT-03** (ADMIN-19, found on preprod on 2026-12-28): a product can have a negative price. To reproduce it, send a valid product with the price -1 to the products API. It is accepted instead of getting 422.
- **ADMIN-DEFECT-04** (ADMIN-20, found on preprod on 2026-12-28): deleting an account that does not exist answers 500 and names an internal class. To reproduce it, call `DELETE /users/{id}` as an admin with an ID that no account has. The answer should be 404.

## Not covered

- Limits: the longest name, slug or price allowed, and how many records a page shows.
- Creating, removing or demoting admins, and whether an admin can delete their own account.
- A record of who changed what, and two admins editing the same record at once.
- What an admin sees when the sign-in expires while they work. It lasts 300 seconds.
- Replies to messages: who may send them, and whether the customer is told.
- The settings page, product images and stock levels.
- How long customer data is kept, and what the admin area shows when the API is slow or offline.
