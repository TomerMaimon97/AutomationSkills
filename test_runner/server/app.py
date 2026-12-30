"""Builds the server. ``main.py`` starts it online and ``local.py`` on this computer."""

from typing import Final

from fastapi import FastAPI, Request
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse

from resources.messages import LogMessage, ServerMessage
from test_runner.server.request_guard import RequestGuard
from test_runner.server.request_limiter import RequestLimiter
from test_runner.server.routes import (
    assistant,
    bugs_page,
    cases_page,
    dashboard_page,
    runs_page,
    site,
)
from test_runner.server.storage.question_counter import TooManyQuestionsError
from test_runner.server.storage.records import RecordConflictError, RecordNotFoundError
from test_runner.server.types.services import Services
from utilities.logger import Logger
from utilities.types.answer_writer import AnswerError

MOST_PROBLEMS: Final = 20


def _invalid(_: Request, error: Exception) -> JSONResponse:
    """Name the wrong fields, without repeating what was sent."""
    problems = error.errors() if isinstance(error, RequestValidationError) else ()
    fields = [
        {"field": ".".join(str(part) for part in problem["loc"][1:]), "problem": problem["msg"]}
        for problem in problems[:MOST_PROBLEMS]
    ]
    return JSONResponse({"detail": ServerMessage.INVALID, "fields": fields}, 422)


def _not_found(_: Request, error: Exception) -> JSONResponse:
    return JSONResponse({"detail": str(error)}, 404)


def _conflict(_: Request, error: Exception) -> JSONResponse:
    return JSONResponse({"detail": str(error)}, 409)


def _unavailable(_: Request, error: Exception) -> JSONResponse:
    Logger.error(LogMessage.DATABASE_PROBLEM.format(problem=error))
    return JSONResponse({"detail": ServerMessage.UNAVAILABLE}, 503)


def _asked_enough(_: Request, error: Exception) -> JSONResponse:
    return JSONResponse({"detail": str(error)}, 429)


def _no_answer(_: Request, error: Exception) -> JSONResponse:
    Logger.warning(LogMessage.AI_PROBLEM.format(problem=error))
    return JSONResponse({"detail": ServerMessage.NO_ANSWER}, 503)


def create_app(services: Services, limiter: RequestLimiter | None = None) -> FastAPI:
    """Return a server that uses these services."""
    # The generated documentation pages load scripts from elsewhere, so they are off.
    app = FastAPI(title="Test Runner", docs_url=None, redoc_url=None, openapi_url=None)
    app.state.services = services
    app.add_middleware(
        RequestGuard,
        limiter=limiter or RequestLimiter(),
        address_header=services.address_header,
    )
    app.add_exception_handler(RequestValidationError, _invalid)
    app.add_exception_handler(RecordNotFoundError, _not_found)
    app.add_exception_handler(RecordConflictError, _conflict)
    app.add_exception_handler(ConnectionError, _unavailable)
    app.add_exception_handler(TooManyQuestionsError, _asked_enough)
    app.add_exception_handler(AnswerError, _no_answer)
    for page in (site, dashboard_page, cases_page, bugs_page, runs_page, assistant):
        app.include_router(page.router)
    return app
