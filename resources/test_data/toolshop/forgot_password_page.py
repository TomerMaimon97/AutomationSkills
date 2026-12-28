"""Test data for the forgot-password page."""

import re

from utilities.types.json import Json

REQUEST_ACCEPTED: Json = {"success": True}
# Several words. The key of a text, such as page.forgot-password.confirm, has no spaces.
READABLE_TEXT = re.compile(r"\w+\s+\w+")
