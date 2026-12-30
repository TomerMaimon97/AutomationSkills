"""The address behind the AI button, which is on every page."""

from fastapi import APIRouter, Request

from resources.names import ServerPath
from test_runner.server.access import SharedServices
from test_runner.server.assistant import Assistant
from test_runner.server.types.assistant import AssistantAnswer, AssistantQuestion
from utilities.types.answer_writer import AnswerError

router = APIRouter()


@router.post(ServerPath.ASSISTANT)
def ask(question: AssistantQuestion, request: Request, shared: SharedServices) -> AssistantAnswer:
    """Answer a question about the test results. Everyone may ask, within limits."""
    if shared.writer is None:
        raise AnswerError
    assistant = Assistant(shared.database, shared.writer, shared.visitor_key)
    return assistant.answer(question, request.state.visitor)
