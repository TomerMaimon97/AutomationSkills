"""Test data for the home page."""

from utilities.types.json import Json

MOCKED_PRODUCT = "Left-handed Moon Hammer"
NO_RESULTS = "There are no products found."
SERVER_ERROR: Json = {"message": "Server Error"}


def search_result(name: str) -> Json:
    """Return a search response with one made-up product of this name."""
    return {
        "current_page": 1,
        "last_page": 1,
        "per_page": 9,
        "from": 1,
        "to": 1,
        "total": 1,
        "data": [
            {
                "id": "mocked",
                "name": name,
                "description": "Exists only in this test.",
                "price": 12.34,
                "is_location_offer": False,
                "is_rental": False,
                "co2_rating": "A",
                "in_stock": True,
                "stock": 1,
                "is_eco_friendly": False,
                "product_image": {"file_name": "pliers01.avif", "title": name},
                "category": {"id": "mocked", "name": "Hammer", "slug": "hammer"},
                "brand": {"id": "mocked", "name": "Moon Tools"},
            }
        ],
    }


MOCKED_SEARCH = search_result(MOCKED_PRODUCT)
