# Admin test plan

Requirements: [admin.md](../../srs/toolshop/admin.md)

Every test runs only on the private copy. "Each role" means signed out, a customer and an admin.

| Test case | Test | Requirements | Kind | Level | Environments | prod_safe | Smoke | Expected result |
|---|---|---|---|---|---|---|---|---|
| TC-0250 | `test_reports_are_only_for_admins` | ADMIN-04 | Security, Happy path | API | preprod | no | no | For each of the seven reports: signed out gets 401, a customer gets 403 and an admin gets 200 |
| TC-0251 | `test_only_an_admin_can_delete_a_catalogue_record` | ADMIN-07 | Security, Happy path | API | preprod | no | no | For a brand, a category and a product: signed out gets 401 and a customer gets 403, and the record can still be read. An admin then gets 204, and reading it gets 404 |
| TC-0252 | `test_brand_or_category_in_use_cannot_be_deleted` | ADMIN-08 | Negative, State | API | preprod | no | no | For a brand and a category with one product: an admin's deletion gets 409 and the record can still be read. After the product is deleted, the same call gets 204 |
| TC-0253 | `test_taken_slug_is_refused` | ADMIN-11 | Negative | API | preprod | no | no | For a brand and a category: a second one with another name and the same slug gets 409 and a message about the slug, and the search finds no record with the second name |
| TC-0254 | `test_only_an_admin_can_create_or_change_the_catalogue` | ADMIN-09 | Security, Happy path | API | preprod | no | no | For `POST`, `PUT` and `PATCH` on a brand, a category and a product: an admin's request succeeds and the new values are read back. The same kind of request then gets 401 signed out and 403 from a customer, and changes nothing. **Known defect ADMIN-DEFECT-02:** the signed-out request succeeds |
| TC-0255 | `test_only_an_admin_can_list_or_search_customers` | ADMIN-12 | Security, Happy path | API | preprod | no | no | The list gives signed out 401, a customer 403 and an admin 200. Searching for another new customer's last name gives signed out 401 and an admin that customer. A customer who searches gets 403. **Known defect ADMIN-DEFECT-01:** the customer gets 200 with the other customer's personal details |
| TC-0256 | `test_customer_cannot_change_another_account` | ADMIN-14 | Security, Happy path | API | preprod | no | no | `PUT` and `PATCH` from another customer get 403, and the owner's details stay the same. An admin's `PATCH` of the phone number succeeds and the owner reads the new number |
| TC-0257 | `test_only_an_admin_can_delete_an_account` | ADMIN-15 | Security, Happy path | API | preprod | no | no | Signed out gets 401 and another customer gets 403, and the owner can still sign in. An admin then gets 204, and the customer search no longer finds the account |
| TC-0258 | `test_order_list_depends_on_the_role` | ADMIN-16 | Security | API | preprod | no | no | Two new customers place one order each. Each customer's list holds only their own order, and the admin's list holds both |
| TC-0259 | `test_admin_can_set_every_order_status` | ADMIN-17 | Happy path, Negative | API | preprod | no | no | On hold, awaiting shipment, shipped and completed are each accepted and read back; awaiting fulfilment is set first. An unknown status then gets 422 and the order stays completed |
| TC-0260 | `test_admin_can_set_a_message_status` | ADMIN-18 | Happy path | API | preprod | no | no | In progress, resolved and new are each accepted and read back |
| TC-0261 | `test_negative_price_is_refused` | ADMIN-19 | Negative, Edge | API | preprod | no | no | An admin creates a product for 0.01. The same request with another name and the price -1 gets 422. **Known defect ADMIN-DEFECT-03:** the product is created |
| TC-0262 | `test_deleting_an_unknown_account_is_not_found` | ADMIN-20 | Negative, Security | API | preprod | no | no | An admin gets 404 and the body names no internal class. **Known defect ADMIN-DEFECT-04:** the answer is 500 |
| TC-0263 | `test_admin_pages_are_closed_to_everyone_else` | ADMIN-01, ADMIN-02 | Security | UI | preprod | no | no | Signed out, each of the eleven admin pages leads to `/auth/login`. A customer who opens one of the six pages checked in ADMIN-02 leaves the admin address and does not see the page's heading |
| TC-0264 | `test_admin_lands_on_the_dashboard` | ADMIN-03 | Happy path | UI | preprod | no | yes | Signing in through the form opens `/admin/dashboard`, with the sales over the years and at least one row under the latest orders |
| TC-0265 | `test_admin_can_add_a_brand` | ADMIN-09 | Happy path | UI | preprod | no | no | After saving a new brand on the brands screen, the list shows its name, and the API returns it with the same name and slug |

## Test data

- **Admin sign-in:** the published seeded admin account, read from `TOOLSHOP_ADMIN_EMAIL` and `TOOLSHOP_ADMIN_PASSWORD`. Both names go in `.env.example` without values, and in `EnvironmentVariable`. Toolshop publishes both values.
- **Protecting the admin account:** three wrong passwords lock it for everybody. A missing variable must stop the test before any request. After one refused sign-in, no test and no parallel worker may try again. Never change, sign out, delete or edit this account, and never use it in a failed sign-in. TC-0264 uses the form, so it first needs the API sign-in to have worked.
- **Admin token:** it lasts 300 seconds, so do not keep one for the whole run. TC-0265 opens the shop with a token from the API instead of the form.
- **Customers:** registered by the test with `AccountFactory`. The seeded customers are never used. In TC-0255 the last name is unique, so the search returns only made-up details.
- **Brands, categories and products:** created by the test as an admin, with a unique name and slug. A product also needs a category, a brand and an existing `product_image_id`, taken from `GET /products`. TC-0252 creates its own brand and category for its product.
- **Cleaning up:** a fixture deletes the test's records as an admin, products first, also when a check fails. In TC-0254 and TC-0261 the defect creates a record that should not exist. Register the response for cleaning up before checking it.
- **Orders** (TC-0258, TC-0259): a new customer's cart with one product, sent to `POST /invoices` with cash on delivery and an address that the shop accepts. They cannot be deleted, so each run leaves three orders and their customers.
- **Admin's order list** (TC-0258): it has several pages. Read them until both orders are found or the pages end.
- **Order status** (TC-0259): send a status message of 5 to 50 characters every time, because Q6 leaves open whether it is optional. Use only the order given in the table.
- **Message** (TC-0260): sent by a new customer. It cannot be deleted, so each run leaves one.
- **Unknown account** (TC-0262): a correctly formed random ID that `GET /users/{id}` does not find. Never a changed copy of a real ID.
- **Defect tests:** in TC-0254, make every admin check before the refused request, and wrap only the status check of the signed-out case. Make signed out and customer separate cases, because a known defect ends the test. Whether a customer's request is refused now was not tried; if it is not, wrap that check with the same defect.

## Not planned

- ADMIN-02, what the customer sees instead: waits for Q5. Only the six pages named in the requirement were checked.
- ADMIN-05 and ADMIN-06: blocked by Q3. TC-0250 checks who may read these reports, not their figures.
- ADMIN-10 and ADMIN-13: removed; they described defects that TC-0254 and TC-0255 now cover.
- ADMIN-11, changing a record to a taken slug, or a brand and a category with the same slug: the requirement covers only new records of one kind.
- ADMIN-17 and ADMIN-18, a customer setting a status: waits for Q4. Another customer's message belongs to the account page.
- ADMIN-17, other orders of the statuses and leaving out the message: waits for Q6.
- ADMIN-18, on hold: waits for Q7.
- ADMIN-19, a price of zero: waits for Q8.
- Deleting a customer who has orders: waits for Q9. Asking before a deletion: waits for Q10.
- Security, creating or demoting admins, and injection in names and the search: no requirement yet. The contract tests send hostile input to the API.
- State, double submit, two admins at once and an expired sign-in: no requirement describes them.
- Edge, the longest names and prices, and page sizes: no limit is stated.
- Failure, server errors and slow answers: the requirements do not say what the admin pages show.
- Accessibility: no requirement covers the admin pages.
- Compatibility: no separate tests. TC-0264 is the smoke test to run in other browsers.
- Performance: no limit is stated for the admin area.
