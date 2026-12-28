# Home requirements

Source: the behaviour of the live shop and its [API documentation](https://api.practicesoftwaretesting.com/api/documentation), API version 5.0. Analysed on 2026-12-28.

The home page holds the product list and its search. This is a small first set about the search. The full requirements come in phase 4.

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

## Contradictions

None found.

## Questions

- **Q1** (HOME-01): does the search also look at other fields, such as the description? Only names were seen to match.
- **Q2** (HOME-07): what should the shop say when a search fails? It says "There are no products found.", the same as for a search with no match, which can mislead the user. The buggy version keeps the old products on the page instead.
- **Q3**: what should an empty search return? The live API returns nothing, while the buggy version returns every product.
- **Q4**: should accents matter? On the live API, `é` returns products that contain `e`. On the private copy, it returns nothing.
- **Q5**: how long may the search text be? No limit is documented, and 3,000 characters were accepted.

## Known defects

- **DEFECT-01** (HOME-02, found on preprod on 2026-12-28): if the first product list arrives after the search results, it replaces them. The page then shows unfiltered products under "Searched for: pliers". To reproduce it, delay the first `/products` response until the results are shown. `HomePage.open()` waits for the first list, so the current tests do not trigger it.

## Not covered

- Sorting, filters and moving between pages in the shop.
- What the shop shows while a search is slow.
- Limits on how often one visitor may search.
