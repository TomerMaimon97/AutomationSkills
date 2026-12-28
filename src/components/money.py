"""Amounts of money as the Toolshop shows them."""

import re
from decimal import Decimal


class Money:
    """Reads shown amounts, such as ``$1,400.85`` or ``- $19.78``."""

    _not_the_number = re.compile(r"[^\d.]")

    @classmethod
    def read(cls, text: str) -> Decimal:
        """Return the amount without its sign, as discounts are shown with a minus."""
        return Decimal(cls._not_the_number.sub("", text))
