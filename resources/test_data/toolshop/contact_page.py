"""Test data for messages to the shop."""

import secrets

from resources.types.toolshop.contact_page import ContactMessage, RefusedFile
from utilities.types.upload import Upload

LONGEST_TEXT = 250
# An empty text is a wrong email too. TC-0181
BAD_EMAILS = ("abc", "")
BAD_EMAIL = "valid email address"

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
        reason="only accept txt files",
    ),
)


class ContactMessageFactory:
    """Makes messages with a text that no other message has."""

    _subject = "webmaster"

    def build(self, length: int = 60) -> ContactMessage:
        """Return a new message whose text has exactly this length."""
        return ContactMessage(subject=self._subject, text=secrets.token_hex(length)[:length])
