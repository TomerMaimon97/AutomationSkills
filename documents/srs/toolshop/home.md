# Home requirements

Source: the behaviour of the live shop and its [API documentation](https://api.practicesoftwaretesting.com/api/documentation), API version 5.0. Analysed on 2026-12-28.

The home page holds the product list and its search. This is a small first set about the search. The full requirements come in phase 4.

## Requirements

| ID | Requirement | Source | Priority | State | Questions |
|---|---|---|---|---|---|
| HOME-01 | A search returns only products whose name contains the search text, in upper or lower case. | `GET /products/search?q=pliers` | High | Partly | Q1 |
| HOME-02 | After a search, the shop shows the text that was searched for and only the matching products. | Shop home page | High | Ready | |
| HOME-03 | The shop lists exactly the products that the search API returns. | Shop home page and its search request | High | Ready | |

## Contradictions

None found.

## Questions

- **Q1** (HOME-01): does the search also look at other fields, such as the description? Only names were seen to match.

## Not covered

- Empty, very short, very long or special-character searches.
- Searches with no match, sorting, filters and paging.
- What the shop shows when the search fails or is slow.
