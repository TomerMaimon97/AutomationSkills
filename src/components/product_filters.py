"""The sorting and the filters beside a Toolshop product list."""

from dataclasses import dataclass, field

from resources.messages import Step
from resources.types.toolshop.products_page import ProductSort
from utilities.integrations.allure_utils.allure_report import AllureReport
from utilities.integrations.playwright_utils.playwright_element import Element
from utilities.integrations.playwright_utils.playwright_page import BrowserPage


@dataclass(slots=True)
class ProductFilters:
    """The sorting box, and the boxes for categories, brands and eco-friendly products."""

    page: BrowserPage
    sort: Element = field(init=False)
    category_groups: Element = field(init=False)
    main_categories: Element = field(init=False)
    ticked_categories: Element = field(init=False)
    brands: Element = field(init=False)
    eco_friendly: Element = field(init=False)

    def __post_init__(self) -> None:
        self.sort = self.page.by_test_id("sort")
        # The boxes that are in no list themselves. Each holds the list of its subcategories.
        self.category_groups = self.page.by_css(
            "#filters .checkbox:not(ul .checkbox):has([data-test^='category-'])"
        )
        self.main_categories = self.category_groups.by_css(":scope > label")
        self.ticked_categories = self.page.by_css("#filters [data-test^='category-']:checked")
        self.brands = self.page.by_css("#filters [data-test^='brand-']")
        self.eco_friendly = self.page.by_test_id("eco-friendly-filter")

    def subcategories(self, index: int) -> Element:
        """Return the subcategories below one main category, counted from 0."""
        return self.category_groups.nth(index).by_css("ul label")

    def sort_by(self, sort: ProductSort) -> None:
        """Choose a sorting."""
        with AllureReport.step(Step.SORT_PRODUCTS.format(order=sort)):
            self.sort.select(sort)

    def tick_category(self, category_id: str | int) -> None:
        """Tick a main category or a subcategory."""
        self._tick(f"category-{category_id}")

    def tick_brand(self, brand_id: str | int) -> None:
        """Tick a brand."""
        self._tick(f"brand-{brand_id}")

    def tick_eco_friendly(self) -> None:
        """Tick the filter for eco-friendly products."""
        with AllureReport.step(Step.TICK_FILTER.format(name="eco-friendly")):
            self.eco_friendly.click()

    def _tick(self, name: str) -> None:
        with AllureReport.step(Step.TICK_FILTER.format(name=name)):
            self.page.by_test_id(name).click()
