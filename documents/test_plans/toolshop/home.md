# Home test plan

Requirements: [home.md](../../srs/toolshop/home.md)

| Test case | Test | Requirements | Kind | Level | Environments | prod_safe | Smoke | Expected result |
|---|---|---|---|---|---|---|---|---|
| TC-0001 | `test_search_returns_only_matching_products` | HOME-01 | Happy path | API | all | yes | yes | 200, the known product is present and every name contains the text |
| TC-0002 | `test_search_shows_only_matching_products` | HOME-02 | Happy path | UI | all | yes | yes | The caption shows the text, the known product is visible and every name contains the text |
| TC-0003 | `test_shop_lists_what_the_search_api_returns` | HOME-03 | Happy path | UI | all | yes | yes | With a mocked response, exactly the mocked products are shown, in the same order |
| TC-0004 | `test_search_ignores_upper_and_lower_case` | HOME-01 | Edge | API | all | yes | no | Both spellings return the same products, and at least one |
| TC-0005 | `test_search_for_two_words_matches_the_whole_text` | HOME-01 | Edge | API | all | yes | no | At least one product, and every name contains both words as typed |
| TC-0006 | `test_search_without_a_match_returns_an_empty_list` | HOME-04 | Negative | API | all | yes | no | 200, total 0, no products |
| TC-0007 | `test_page_after_the_last_is_empty_and_keeps_the_total` | HOME-06 | Edge | API | all | yes | no | 200, no products, the same total as page 1 |
| TC-0008 | `test_shop_says_when_nothing_matches` | HOME-05 | Negative | UI | all | yes | no | The search succeeds, the "no products" message is shown and no product is listed |
| TC-0009 | `test_search_works_again_after_a_server_error` | HOME-07 | Failure, State | UI | all | yes | no | After a mocked 500, the next search shows its products |
| TC-0010 | `test_markup_in_a_product_name_is_shown_as_text` | HOME-08 | Security | UI | all | yes | no | The mocked name appears exactly as typed, tags included |
| TC-0011 | `test_search_treats_hostile_text_as_plain_text` | HOME-10 | Security | API | preprod | no, `intrusive` | no | 200 and no products for each hostile text |
| TC-0012 | `test_markup_in_the_search_text_is_shown_as_text` | HOME-09 | Security | UI | preprod | no, `intrusive` | no | The caption shows the text exactly as typed, tags included |
| TC-0029 | `test_home_page_has_no_new_severe_accessibility_problems` | HOME-26 | Accessibility | Accessibility | all | yes | yes | A scan finds no serious or critical problem except HOME-DEFECT-04 and HOME-DEFECT-05. It fails on staging, whose images lack text and whose contrast is too low |
| TC-0030 | `test_search_answers_every_request_of_five_visitors` | HOME-27 | Performance | Load | preprod | no, `load` | no | Five visitors search for 20 seconds and no request fails. Response times are reported without a verdict |

## Test data

- Search text `pliers` and the product `Combination Pliers`, which are part of the shop's starting data. Nothing is created.
- Three made-up products, one of them out of stock, returned to the browser by the mock. They never reach the server, so a version with markup in the name is safe on public sites.
- Hostile texts in `resources/test_data/toolshop/products_page.py`. They only read, and are sent only to the private copy.

## Not planned

- HOME-01, whether other fields are searched: waits for Q1.
- HOME-07, the message after a failed search: waits for Q2.
- Empty, missing, space-only, accented and very long searches: wait for Q3, Q4 and Q5.
- Negative, a wrong type of page number and one-character searches: left to the contract tests in phase 5, which generate them.
- State, double submit and the back button: planned for phase 5 with moving between pages. Searching changes no data.
- Security, data leaked in error responses: no input was found that makes the search fail. The contract tests in phase 5 look for one.
- Security, login and roles: the search is public and shows no personal data.
- Security, rate limits: no limit is documented, and testing for one would load the site.
- Failure, slow responses: planned for phase 5 with the loading state.
- Accessibility of keyboard use and of other states, such as search results: planned for phase 5.
- Performance, response times and more visitors: wait for Q15.
- Compatibility: planned for phase 5 with the rest of the home page.
- HOME-DEFECT-01, a late first product list: needs its own UI test with mocked responses, in phase 5.
