"""The messages page of the Toolshop API, behind the contact form."""

from dataclasses import dataclass

from resources.messages import Step
from resources.names import ApiPath
from resources.types.toolshop.contact_page import ContactMessage, MessageStatus
from utilities.integrations.allure_utils.allure_report import AllureReport
from utilities.integrations.playwright_utils.playwright_api import ApiClient
from utilities.types.response import Response
from utilities.types.upload import Upload


@dataclass(frozen=True, slots=True)
class MessagesPage:
    """Calls about messages to the shop, which cannot be deleted. Tests decide what to check."""

    api: ApiClient

    def send(self, message: ContactMessage, token: str) -> Response:
        """Send a message as the customer that the token belongs to."""
        with AllureReport.step(Step.SEND_MESSAGE):
            return self.api.post(ApiPath.MESSAGES, message.as_json(), token=token)

    def send_as_guest(self, message: ContactMessage, name: str, email: str | None) -> Response:
        """Send a message without an account. An email of ``None`` is left out."""
        with AllureReport.step(Step.SEND_GUEST_MESSAGE):
            return self.api.post(ApiPath.MESSAGES, message.as_guest_json(name, email))

    def list_own(self, token: str | None) -> Response:
        """List the messages of the customer that the token belongs to."""
        with AllureReport.step(Step.LIST_MESSAGES):
            return self.api.get(ApiPath.MESSAGES, token=token)

    def read(self, message_id: str | int, token: str) -> Response:
        """Read one message and its replies."""
        with AllureReport.step(Step.READ_MESSAGE.format(message_id=message_id)):
            return self.api.get(ApiPath.MESSAGE.format(message_id=message_id), token=token)

    def reply(self, message_id: str | int, text: str, token: str) -> Response:
        """Reply to a message."""
        with AllureReport.step(Step.REPLY.format(message_id=message_id)):
            return self.api.post(
                ApiPath.MESSAGE_REPLY.format(message_id=message_id), {"message": text}, token=token
            )

    def change_status(self, message_id: str | int, status: MessageStatus, token: str) -> Response:
        """Change the status of a message."""
        with AllureReport.step(
            Step.CHANGE_MESSAGE_STATUS.format(message_id=message_id, status=status)
        ):
            return self.api.put(
                ApiPath.MESSAGE_STATUS.format(message_id=message_id),
                {"status": status},
                token=token,
            )

    def attach(self, message_id: str | int, file: Upload, token: str | None = None) -> Response:
        """Attach a file to a message, as a guest when no token is given."""
        with AllureReport.step(Step.ATTACH_FILE.format(name=file.name, message_id=message_id)):
            return self.api.post_file(
                ApiPath.MESSAGE_ATTACHMENT.format(message_id=message_id), file, token=token
            )
