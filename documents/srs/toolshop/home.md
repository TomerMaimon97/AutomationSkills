# Home requirements

Source: the behaviour of the live shop and its [API documentation](https://api.practicesoftwaretesting.com/api/documentation), API version 5.0. Analysed on 2026-12-28.

The home page holds the product list, its search, sorting, filters and paging. HOME-01 to HOME-10 cover the search. HOME-11 onwards were added from the private copy (shop v6.0.0, API 5.0) and the API documentation. "Documentation" in the table means the API documentation, and "seen" means observed on the private copy.

## Requirements

| ID | Requirement | Source | Priority | State | Questions |
|---|---|---|---|---|---|
| HOME-01 | A search returns only products whose name contains the search text, in upper or lower case. | `GET /products/search?q=pliers` | High | Partly | Q1 |
| HOME-02 | After a search, the shop shows the text that was searched for and only the matching products. | Shop home page | High | Ready | |
| HOME-03 | The shop lists exactly the products that the search API returns, in the same order. | Shop home page and its search request | High | Ready | |
| HOME-04 | A search that matches nothing succeeds and returns an empty list with a total of 0. | `GET /products/search?q=zzqxnomatch` | Medium | Ready | |
| HOME-05 | When nothing matches, the shop says that no products were found. | Shop home page | Medium | Ready | |
| HOME-06 | A results page after the last one is empty and reports the same total. | `GET /products/search?q=pliers&page=99` | Low | Ready | |
| HOME-07 | *Inferred:* after a search fails, the user can search again and see the results. A failed request should not break the page. | Shop home page | Medium | Partly | Q2 |
| HOME-08 | *Inferred:* markup in a product name is shown as text and never run. Names come from the server, and running them would let stored data attack visitors. | Shop home page | High | Ready | |
| HOME-09 | *Inferred:* markup in the search text is shown as text and never run. The shop repeats the text on the page. | Shop home page | High | Ready | |
| HOME-10 | *Inferred:* the search API uses the search text only as text to look for, so database commands in it have no effect. The text comes from any visitor. | `GET /products/search` | High | Ready | |
| HOME-11 | Sorting by name or by price, in either direction, orders the whole list and not only the page on screen. | Documentation: `sort` on `/products`; seen | Medium | Ready | |
| HOME-12 | Sorting by CO₂ rating orders the whole list from A to E or from E to A. | Seen: sort list on the home page | Low | Partly | Q12 |
| HOME-13 | Ticking categories shows only products in any of the ticked categories. | Seen: home page, Hammer and Hand Saw | Medium | Ready | |
| HOME-14 | Ticking a main category also ticks all of its subcategories and shows their products. | Seen: home page, Hand Tools | Medium | Partly | Q8 |
| HOME-15 | Ticking a brand shows only products of that brand. | Documentation: `by_brand` on `/products`; seen | Medium | Ready | |
| HOME-16 | The price range shows only products priced from the lower to the upper limit. | Documentation: `between` on `/products`; seen | Medium | Partly | Q11 |
| HOME-17 | The eco-friendly filter shows only products that the API marks as eco-friendly. | Seen: home page, `is_eco_friendly` in the product data | Medium | Ready | |
| HOME-18 | Filters of different kinds apply together: a product must match the category, the brand, the price range and the eco filter. | Seen: home page | Medium | Ready | |
| HOME-19 | Going through all pages shows every product in the list exactly once, sorted or not. *Inferred:* paging splits one list, so nothing may repeat or go missing. | `total` in the `/products` response | High | Ready | |
| HOME-20 | Changing the sorting or a filter returns the user to the first page. | Seen: home page, from the last page | Medium | Ready | |
| HOME-21 | Previous is disabled on the first page and Next on the last page, and a list that fits on one page has no page buttons. | Seen: home page | Low | Ready | |
| HOME-22 | The category filter shows each main category with its subcategories, exactly as the API returns them. | `GET /categories/tree` | Medium | Ready | |
| HOME-23 | *Inferred:* after quick changes to the filters, the list matches the filters that are ticked, whichever response arrives last. | Seen: home page | Medium | Ready | |
| HOME-24 | A search covers products of every price. | Seen: searching `drill` lists 4 products, two of them above the active limit of 100 | Medium | Blocked | Q6 |
| HOME-25 | The active price range also limits search results. | Seen: sorting the `drill` results cuts them to 2 | Medium | Blocked | Q6 |
| HOME-26 | *Inferred:* the home page has no serious or critical accessibility problem under WCAG 2.2, levels A and AA. People who use a keyboard or a screen reader must be able to shop. | Shop home page | High | Ready | |
| HOME-27 | *Inferred:* the search API answers every request without an error while five visitors search at the same time. No limit on the response time has been agreed. | `GET /products/search` | Medium | Partly | Q15 |

## Contradictions

- **HOME-24 and HOME-25**: a new search ignores the price range on the slider, but sorting or filtering the results applies it. With the starting range of 1 to 100, searching `drill` finds 4 products, and choosing any sorting leaves 2. Both are blocked by Q6.

## Questions

- **Q1** (HOME-01): does the search also look at other fields, such as the description? Only names were seen to match.
- **Q2** (HOME-07): what should the shop say when a search fails? It says "There are no products found.", the same as for a search with no match, which can mislead the user. The buggy version keeps the old products on the page instead.
- **Q3**: what should an empty search return? The live API returns nothing, while the buggy version returns every product.
- **Q4**: should accents matter? On the live API, `é` returns products that contain `e`. On the private copy, it returns nothing.
- **Q5**: how long may the search text be? No limit is documented, and 3,000 characters were accepted.
- **Q6** (HOME-24, HOME-25, blocking): should a search respect the price range? The shop does both, depending on what the user does next.
- **Q7**: should the list start with a price range of 1 to 100? It hides five products above 100, and nothing tells the user. The slider goes up to 200.
- **Q8** (HOME-14): when one subcategory is unticked, should the main category stay ticked? It does now, although its products are no longer all shown.
- **Q9**: should a search need at least three characters? The shop ignores `a` and `sa` without a message, while the API accepts one character and documents no minimum.
- **Q10**: should a search clear the ticked categories? It does now. Resetting the search also clears the sorting in the request, but the sorting box still shows the old choice.
- **Q11** (HOME-16): what should a product above 200 do? The slider cannot go higher, so such a product could never be shown.
- **Q12** (HOME-12): are the CO₂ sorting, the eco filter and several categories at once supported? The shop uses them, but the documentation does not mention them.
- **Q13**: should rentals appear in search results? The API returns the crane for `crane`, although the normal list leaves rentals out.
- **Q14**: what should the API answer to an unknown sort column? `sort=bogus,asc` gives a 500 error, which is not documented.
- **Q15** (HOME-27): how fast should a search answer, and with how many visitors at once? Until this is agreed, the load test only reports the times.

## Known defects

- **HOME-DEFECT-01** (HOME-02, found on preprod on 2026-12-28): if the first product list arrives after the search results, it replaces them. The page then shows unfiltered products under "Searched for: pliers". To reproduce it, delay the first `/products` response until the results are shown. `HomePage.open()` waits for the first list, so the current tests do not trigger it.
- **HOME-DEFECT-02** (HOME-19, found on preprod on 2026-12-28): without sorting, some products appear twice and others never. To reproduce it, open the home page and go through all pages without choosing a sorting. The list has 45 products but only 37 different ones appear; Washers is on pages 1 and 5. With a sorting chosen, all 45 appear.
- **HOME-DEFECT-03** (HOME-23, found on preprod on 2026-12-28): a late response to an earlier filter replaces the newer list. To reproduce it, tick Drill, hold back that `/products` response, tick the eco-friendly filter, then release the response. Two drills appear although neither is eco-friendly. It also happened once without any delay, when both boxes were ticked quickly. The cause looks the same as in HOME-DEFECT-01.
- **HOME-DEFECT-04** (HOME-26, found on preprod on 2026-12-28): the language button shows the current language, but its accessible name does not contain that text. Someone using voice control cannot select it by the text they see. axe rule: `label-content-name-mismatch`.
- **HOME-DEFECT-05** (HOME-26, found on preprod on 2026-12-28): the three category lists contain `fieldset` elements directly, where only list items are allowed, so a screen reader may announce the lists wrongly. axe rule: `list`.

## Not covered

- What the shop shows while a search is slow.
- Limits on how often one visitor may search.
- What the shop shows when the product list, the brands or the categories fail to load.
- Whether sorting, filters and the page number should survive a reload or the Back button. A reload clears them.
- Using the price slider with a screen reader: both handles have the same name.
- Comparing products, the chat and the live activity panel, which are also on this page.
