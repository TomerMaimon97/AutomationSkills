# Category requirements

Source: the Toolshop [API documentation](https://api.practicesoftwaretesting.com/api/documentation), API version 5.0, and the behaviour of the private copy (shop v6.0.0 and its API). Analysed on 2026-12-28.

A category page, such as `/category/hand-tools`, lists the products of one main category. Its sorting, filters and paging look like those of the home page, but it has no search and no price range. "Documentation" in the table means the API documentation, and "seen" means observed on the private copy.

## Requirements

| ID | Requirement | Source | Priority | State | Questions |
|---|---|---|---|---|---|
| CATEGORY-01 | The page of a main category lists the products of all its subcategories and no others. | Seen: `/category/hand-tools`, 25 products | High | Ready | |
| CATEGORY-02 | The heading and the browser title name the open category. | Seen: `/category/hand-tools`, `/category/power-tools` | Low | Ready | |
| CATEGORY-03 | The category filter offers only the open category and its subcategories. | Seen: `/category/hand-tools`; `/categories/tree` with `by_category_slug` | Medium | Ready | |
| CATEGORY-04 | Ticking subcategories shows only products in any of the ticked ones. | Seen: Hammer and Wrench | Medium | Ready | |
| CATEGORY-05 | The brand and eco-friendly filters narrow the list without adding products from other categories. | Seen: MightyCraft Hardware, eco filter | Medium | Ready | |
| CATEGORY-06 | Sorting by name or price orders the whole category and returns the user to the first page. | Seen: sorted by price from page 2 | Medium | Ready | |
| CATEGORY-07 | Going through all pages shows every product of the category exactly once. *Inferred:* paging splits one list, so nothing may repeat or go missing. | `total` in the `/products` response | High | Ready | |
| CATEGORY-08 | *Inferred:* choosing another category from the menu opens its first page. Its products would otherwise look missing. | Seen: categories menu | High | Ready | |
| CATEGORY-09 | *Inferred:* after moving to another category, the sorting and filters on screen match the list. | Seen: categories menu | Medium | Partly | Q2 |
| CATEGORY-10 | When no product matches the filters, the page says that no products were found. | Seen: eco filter with Pliers | Low | Ready | |
| CATEGORY-11 | *Inferred:* prices have two decimals, as they do on the home and product pages. | Seen: `/category/power-tools` | Low | Ready | |
| CATEGORY-12 | An address with an unknown category lists no products. | Seen: `/category/nope` | Low | Partly | Q1 |
| CATEGORY-13 | Choosing a product opens its product page. | Seen: `/category/hand-tools` | High | Ready | |

## Contradictions

None that block a requirement. The documentation lists a 404 answer for `/categories/tree` without saying when it applies, and an unknown category gives 200 with an empty list (Q1).

## Questions

- **Q1** (CATEGORY-12): should an unknown category show a "not found" page? The page now invents a heading from the address, such as "Category: Nope", and shows an empty list.
- **Q2** (CATEGORY-09): should the sorting and filters be kept or cleared when the category changes? Either would do, as long as the page and the list agree.
- **Q3**: should a subcategory have its own page? `/category/hammer` lists its products, but the category filter is empty, the browser title has no category name and the console shows an error. No menu links there.
- **Q4**: is filtering by `by_category_slug` supported? The page depends on it, but the documentation of `/products` does not mention it. The documented `by_category` returns nothing for a main category's ID.
- **Q5**: should this page have a price range? The home page starts at 1 to 100, so products above 100 are seen here but not there.

## Known defects

- **CATEGORY-DEFECT-01** (CATEGORY-08, found on preprod on 2026-12-28): the page number is carried over to the next category. To reproduce it, open `/category/hand-tools`, go to page 3, then choose Power Tools in the menu. The shop asks for page 3 and says that no products were found, although there are 8.
- **CATEGORY-DEFECT-02** (CATEGORY-07, found on preprod on 2026-12-28): without sorting, products repeat and others never appear. To reproduce it, go through the three pages of `/category/hand-tools`. Only 20 of the 25 products appear, and Sledgehammer is on pages 1 and 2. It resembles HOME-DEFECT-02 on the home page.
- **CATEGORY-DEFECT-03** (CATEGORY-09, found on preprod on 2026-12-28): old choices stay on screen without being applied. To reproduce it, sort Hand Tools by price from high to low, tick a brand, then choose Power Tools in the menu. The sorting and the tick remain, but the list is unsorted and shows both brands.
- **CATEGORY-DEFECT-04** (CATEGORY-11, found on preprod on 2026-12-28): prices lose their last zero. `/category/power-tools` shows $46.5 for Cordless Drill 12V, while the home page shows $46.50.

## Not covered

- What the page shows while the list is slow or when it fails to load.
- Whether sorting, filters and the page number should survive a reload or the Back button.
- What a category with no products should show.
- The Special Tools category in the menu, which was not examined.
