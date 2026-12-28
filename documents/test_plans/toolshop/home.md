# Home test plan

Requirements: [home.md](../../srs/toolshop/home.md)

| Test | Requirements | Level | Environments | prod_safe | Smoke | Expected result |
|---|---|---|---|---|---|---|
| `test_search_returns_only_matching_products` | HOME-01 | API | all | yes | yes | 200, the known product is present and every name contains the text |
| `test_search_shows_only_matching_products` | HOME-02 | UI | all | yes | yes | The caption shows the text, the known product is visible and every name contains the text |
| `test_shop_lists_what_the_search_api_returns` | HOME-03 | Network | all | yes | yes | With a mocked response, the only product shown is the mocked one |

## Test data

- Search text `pliers` and the product `Combination Pliers`, which are part of the shop's starting data. Nothing is created.
- One made-up product, returned to the browser by the mock. It never reaches the server.

## Not planned

- HOME-01, whether other fields are searched: waits for Q1.
