"""Test data for messages to the shop."""

import secrets
from pathlib import Path

from resources.test_data.toolshop.checkout_page import (
    EMAIL_INVALID,
    EMAIL_MISSING,
    FIRST_NAME_MISSING,
    LAST_NAME_MISSING,
)
from resources.types.toolshop.contact_page import (
    BadEmail,
    ContactField,
    ContactMessage,
    IncorrectForm,
    RefusedFile,
)
from utilities.integrations.pandas_utils.pandas_table import PandasTable
from utilities.types.json import Json
from utilities.types.upload import Upload

LONGEST_TEXT = 250
# TC-0564. Only the form has this limit.
SHORTEST_TEXT = 50
TEXT_TOO_SHORT = f"Message must be minimal {SHORTEST_TEXT} characters"
# An empty text is a wrong email too. TC-0181
BAD_EMAILS = PandasTable(Path(__file__).with_name("contact_page_bad_emails.csv"), BadEmail).rows()
BAD_EMAIL = "valid email address"

MESSAGE_SENT = "Thanks for your message! We will contact you shortly."
MOCKED_MESSAGE: Json = {"id": "mocked"}
GREETING = "Hello {name},"
# The list of messages shows only the start of a text.
SHOWN_START = 20

SUBJECT = "webmaster"
# TC-0180. The second form is right except for the email address.
INCORRECT_FORMS = (
    IncorrectForm(
        name="empty form",
        entered={},
        errors=(
            FIRST_NAME_MISSING,
            LAST_NAME_MISSING,
            EMAIL_MISSING,
            "Subject is required",
            "Message is required",
        ),
    ),
    IncorrectForm(
        name="badly formed email",
        entered={
            ContactField.FIRST_NAME: "Test",
            ContactField.LAST_NAME: "Guest",
            ContactField.EMAIL: BAD_EMAILS[0].email,
            ContactField.SUBJECT: SUBJECT,
            ContactField.TEXT: "A message that is long enough for the form to accept it.",
        },
        errors=(EMAIL_INVALID,),
    ),
)

ONLY_TXT = "only accept txt files"
EMPTY_TEXT_FILE = Upload(name="notes.txt", media_type="text/plain")
# TC-0186. The PDF is declared as text, so only its name gives it away.
REFUSED_FILES = PandasTable(
    Path(__file__).with_name("contact_page_api_files.csv"), RefusedFile
).rows()
# TC-0185. The shop refuses these itself, and judges a file by the type that the browser reports.
FILES_REFUSED_BY_SHOP = PandasTable(
    Path(__file__).with_name("contact_page_shop_files.csv"), RefusedFile
).rows()
# TC-0187. The type passes the check of the shop, and the name fails that of the API.
LOG_FILE = Upload(name="notes.log", media_type="text/plain")


class ContactMessageFactory:
    """Makes messages with a text that no other message has."""

    def build(self, length: int = 60) -> ContactMessage:
        """Return a new message whose text has exactly this length."""
        return ContactMessage(subject=SUBJECT, text=secrets.token_hex(length)[:length])
