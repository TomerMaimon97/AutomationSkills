"""Test data for messages to the shop."""

import secrets

from resources.test_data.toolshop.checkout_page import (
    EMAIL_MISSING,
    FIRST_NAME_MISSING,
    LAST_NAME_MISSING,
)
from resources.types.toolshop.contact_page import ContactMessage, RefusedFile
from utilities.types.json import Json
from utilities.types.upload import Upload

LONGEST_TEXT = 250
# TC-0564. Only the form has this limit.
SHORTEST_TEXT = 50
TEXT_TOO_SHORT = f"Message must be minimal {SHORTEST_TEXT} characters"
# An empty text is a wrong email too. TC-0181
BAD_EMAILS = ("abc", "")
BAD_EMAIL = "valid email address"

MESSAGE_SENT = "Thanks for your message! We will contact you shortly."
MOCKED_MESSAGE: Json = {"id": "mocked"}
GREETING = "Hello {name},"
# The list of messages shows only the start of a text.
SHOWN_START = 20

# TC-0180
ALL_MISSING = (
    FIRST_NAME_MISSING,
    LAST_NAME_MISSING,
    EMAIL_MISSING,
    "Subject is required",
    "Message is required",
)

ONLY_TXT = "only accept txt files"
EMPTY_TEXT_FILE = Upload(name="notes.txt", media_type="text/plain")
# TC-0186
REFUSED_FILES = (
    RefusedFile(
        name="one byte",
        file=Upload(name="notes.txt", media_type="text/plain", content=b"x"),
        reason="Currently we only allow empty files.",
    ),
    # Declared as text, so only its name gives it away.
    RefusedFile(
        name="pdf declared as text",
        file=Upload(name="notes.pdf", media_type="text/plain"),
        reason=ONLY_TXT,
    ),
)
# TC-0185. The shop refuses these itself, and judges a file by the type that the browser reports.
FILES_REFUSED_BY_SHOP = (
    RefusedFile(
        name="one byte",
        file=Upload(name="notes.txt", media_type="text/plain", content=b"x"),
        reason="File should be empty.",
    ),
    RefusedFile(
        name="pdf",
        file=Upload(name="notes.pdf", media_type="application/pdf"),
        reason="File should have a txt extension.",
    ),
)
# TC-0187. The type passes the check of the shop, and the name fails that of the API.
LOG_FILE = Upload(name="notes.log", media_type="text/plain")


class ContactMessageFactory:
    """Makes messages with a text that no other message has."""

    _subject = "webmaster"

    def build(self, length: int = 60) -> ContactMessage:
        """Return a new message whose text has exactly this length."""
        return ContactMessage(subject=self._subject, text=secrets.token_hex(length)[:length])
