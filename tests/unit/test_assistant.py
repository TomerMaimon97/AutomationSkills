"""Tests for the AI assistant, with a fake in place of the AI. They need a database."""

import json
from collections.abc import Iterator
from concurrent.futures import ThreadPoolExecutor
from datetime import date, timedelta

import pytest

from resources.assistant import INSTRUCTIONS, READY_QUESTIONS
from resources.messages import Check, ServerMessage
from resources.names import ServerPath
from resources.test_data.assistant import (
    ANSWER,
    CAUSE,
    CHANGES,
    EARLIER_RUN,
    INVALID_QUESTIONS,
    LARGE_RUN,
    LATER_RUN,
    MANIPULATION,
    QUESTION,
    QUESTION_TEXT,
    SAME_NETWORK,
    SUMMARY,
    VISITORS,
)
from resources.test_data.server import ADDRESS_HEADER, OWNER_TOKEN, RESULT, RUN, UPLOAD_TOKEN
from test_runner.server.app import create_app
from test_runner.server.evidence import LONGEST_DATA, LONGEST_TEXT, MOST_RESULTS
from test_runner.server.storage.question_counter import QuestionCounter, TooManyQuestionsError
from test_runner.server.storage.schema import Schema
from test_runner.server.types.assistant import AssistantAnswer, TextRow
from test_runner.server.types.runs_page import Run
from test_runner.server.types.services import Health, Services
from tests.fixtures.answer_writer import FakeAnswerWriter
from tests.fixtures.shared_database import SharedDatabase
from utilities.integrations.fastapi_utils.fastapi_client import ServerClient
from utilities.integrations.postgres_utils.postgres_database import PostgresDatabase
from utilities.types.json import Json
from utilities.types.server import ServerRequest, ServerResponse
from utilities.verifications.verify import Verify

# From the old day on, which leaves out what the parallel test really saves.
VISITOR_ROWS = "SELECT visitor AS text FROM test_runner.assistant_questions WHERE day >= %s"
ADD_RECORD = """
INSERT INTO test_runner.records (id, kind, content, created_by, updated_by)
VALUES (%s, %s, %s::jsonb, 'a', 'a')"""
OLD_DAY = date(2020, 1, 1)
# Another day, because its counts are really saved while other tests run.
PARALLEL_DAY = date(2019, 1, 1)
OLD_ROW = "INSERT INTO test_runner.assistant_questions VALUES (%s, 'a', 1)"
FORGET_OLD_DAY = "DELETE FROM test_runner.assistant_questions WHERE day = %s"


@pytest.fixture
def writer() -> FakeAnswerWriter:
    """Stand in for the AI."""
    return FakeAnswerWriter(ANSWER)


@pytest.fixture
def site(tables: PostgresDatabase, writer: FakeAnswerWriter) -> ServerClient:
    """Start a server with an assistant."""
    services = Services(
        database=SharedDatabase(tables),
        owner_token=OWNER_TOKEN,
        upload_token=UPLOAD_TOKEN,
        address_header=ADDRESS_HEADER,
        writer=writer,
        visitor_key="made-up",
    )
    return ServerClient(create_app(services))


def add(site: ServerClient, run: dict[str, Json] = RUN) -> int:
    """Store a run, and return its ID."""
    request = ServerRequest(method="POST", path=ServerPath.RUNS, data=run, token=UPLOAD_TOKEN)
    return Verify.response(site.send(request)).has_status(201).fits(Run).id


def ask(
    site: ServerClient, question: dict[str, Json], visitor: str = VISITORS[0], **more: Json
) -> ServerResponse:
    """Ask as one visitor."""
    return site.send(
        ServerRequest(
            method="POST",
            path=ServerPath.ASSISTANT,
            data={**question, **more},
            headers={ADDRESS_HEADER: visitor},
        )
    )


def test_an_answer_links_only_records_that_exist(
    site: ServerClient, tables: PostgresDatabase
) -> None:
    """An ID that the AI makes up does not become a link."""
    tables.execute(ADD_RECORD, ["TC-9999", "case", "{}"])
    answer = Verify.response(ask(site, SUMMARY, run_id=add(site))).has_status(200)

    Verify.value(answer.fits(AssistantAnswer)).equals(
        AssistantAnswer(text=ANSWER, records=("TC-9999",))
    )


def test_a_ready_made_answer_is_written_once(site: ServerClient, writer: FakeAnswerWriter) -> None:
    """The AI is asked once for a summary, and later visitors get the saved answer."""
    run_id = add(site)
    first = ask(site, SUMMARY, run_id=run_id)
    writer.answer = "another answer"

    Verify.value(ask(site, SUMMARY, run_id=run_id).json()).equals(first.json())
    Verify.value(len(writer.asked)).equals(1)


def test_an_answer_is_not_shown_for_anything_else(
    site: ServerClient, writer: FakeAnswerWriter
) -> None:
    """A saved answer belongs to one run, one failure and one kind of question."""
    run_id, other_id = add(site), add(site, LATER_RUN)
    questions: list[dict[str, Json]] = [
        {**SUMMARY, "run_id": run_id},
        {**SUMMARY, "run_id": other_id},
        {**CAUSE, "run_id": run_id},
        {**CAUSE, "run_id": run_id, "result": 2},
        {**CAUSE, "run_id": run_id, "topic": "failure_known"},
    ]
    for number, question in enumerate(questions):
        writer.answer = str(number)
        Verify.value(ask(site, question).json()).equals({"text": str(number), "records": []})


def test_a_bug_recorded_later_renews_the_answer(
    site: ServerClient, tables: PostgresDatabase, writer: FakeAnswerWriter
) -> None:
    """A saved answer about known bugs is written again once a new bug is recorded.

    Flow: get an answer, record a bug, then ask twice: only the first time asks the AI again.
    """
    known: dict[str, Json] = {"topic": "failure_known", "result": 1, "run_id": add(site)}
    ask(site, known)
    tables.execute(ADD_RECORD, ["HOME-DEFECT-01", "bug", '{"test_cases": ["TC-9999"]}'])
    writer.answer = "It is a known bug."

    for _ in range(2):
        Verify.items(ask(site, known).body).includes(writer.answer)
    Verify.value(len(writer.asked)).equals(2)


def test_a_visitor_cannot_change_an_answer_that_others_see(
    site: ServerClient, writer: FakeAnswerWriter
) -> None:
    """Text that a visitor adds to a ready-made question never reaches the AI."""
    ask(site, SUMMARY, run_id=add(site), text=MANIPULATION)

    [(_, data, question)] = writer.asked
    Verify.value(question).equals(READY_QUESTIONS["run_summary"])
    Verify.items(data).excludes(MANIPULATION)


def test_a_failure_is_explained_from_its_own_data(
    site: ServerClient, writer: FakeAnswerWriter
) -> None:
    """A question about one failure sends the data of that failure."""
    ask(site, CAUSE, run_id=add(site))

    [(_, data, _)] = writer.asked
    result = json.loads(data)["result"]
    Verify.value((result["status"], result["case_id"])).equals(("failed", "TC-9999"))


def test_changes_are_worked_out_by_the_server(site: ServerClient, writer: FakeAnswerWriter) -> None:
    """The server compares a run with the one before, so the AI does not have to."""
    add(site, EARLIER_RUN)
    ask(site, CHANGES, run_id=add(site, LATER_RUN))

    [(_, data, _)] = writer.asked
    changes = json.loads(data)["changes_since_previous_run"]
    names = {
        kind: [item["test"].partition("::")[2] for item in changes[kind]]
        for kind in ("newly_failing", "still_failing", "fixed")
    }
    Verify.value(names).equals(
        {
            "newly_failing": ["test_worked", "test_new"],
            "still_failing": ["test_broken"],
            "fixed": ["test_repaired"],
        }
    )


@pytest.mark.parametrize("longest", [LONGEST_DATA, 5_000])
def test_a_large_run_is_shortened_by_whole_results(
    site: ServerClient, writer: FakeAnswerWriter, monkeypatch: pytest.MonkeyPatch, longest: int
) -> None:
    """A large run is cut to the limit by leaving out whole results, and the AI is told how many."""
    monkeypatch.setattr("test_runner.server.evidence.LONGEST_DATA", longest)
    ask(site, SUMMARY, run_id=add(site, LARGE_RUN))

    [(_, sent, _)] = writer.asked
    data = json.loads(sent)
    results = data["results_that_did_not_pass"]
    # Within the limit, with at least one result left.
    Verify.value(len(sent) <= longest).equals(expected=True)
    Verify.value(0 < len(results) <= MOST_RESULTS).equals(expected=True)
    Verify.value({len(item["message"]) for item in results}).equals({LONGEST_TEXT})
    Verify.value(data["left_out"]).equals(40 - MOST_RESULTS)
    Verify.value("shortened" in data).equals(longest != LONGEST_DATA)


def test_visitors_cannot_change_the_instructions(
    site: ServerClient, writer: FakeAnswerWriter
) -> None:
    """Text from visitors and tests is sent as data, and never as part of the instructions."""
    result = {**RESULT, "status": "failed", "message": MANIPULATION}
    run_id = add(site, {**RUN, "results": [result]})

    ask(site, {**QUESTION, "text": MANIPULATION}, run_id=run_id)

    [(instructions, data, question)] = writer.asked
    Verify.value(instructions).equals(INSTRUCTIONS)
    Verify.value(question).equals(MANIPULATION)
    Verify.items(data).includes(MANIPULATION)


def test_each_visitor_has_a_daily_limit(site: ServerClient, writer: FakeAnswerWriter) -> None:
    """A visitor who asked enough is refused, while another one can still ask.

    Flow: use up the limit of one visitor, see the refusal, then ask as another visitor.
    """
    for _ in range(QuestionCounter.most_per_visitor):
        Verify.response(ask(site, QUESTION)).has_status(200)

    refused = ask(site, QUESTION)
    Verify.response(refused).has_status(429)
    Verify.value(refused.json(), Check.ANSWER).equals({"detail": ServerMessage.ASKED_ENOUGH})
    Verify.response(ask(site, QUESTION, VISITORS[1])).has_status(200)
    Verify.value(len(writer.asked)).equals(QuestionCounter.most_per_visitor + 1)


def test_one_network_is_one_visitor(site: ServerClient) -> None:
    """Two addresses of the same network share one limit."""
    for number in range(QuestionCounter.most_per_visitor):
        Verify.response(ask(site, QUESTION, SAME_NETWORK[number % 2])).has_status(200)

    Verify.response(ask(site, QUESTION, SAME_NETWORK[1])).has_status(429)


def test_a_question_counts_even_when_the_ai_fails(
    site: ServerClient, writer: FakeAnswerWriter
) -> None:
    """A question counts for the limit even when the AI gives no answer."""
    writer.answer = None
    for _ in range(QuestionCounter.most_per_visitor):
        Verify.response(ask(site, QUESTION)).has_status(503)

    Verify.response(ask(site, QUESTION)).has_status(429)


def test_a_saved_answer_is_free(site: ServerClient) -> None:
    """A saved answer does not count for the limit, and is still shown after it is reached.

    Flow: save an answer, use up the limit, then see a new question refused and the saved one shown.
    """
    run_id = add(site)
    Verify.response(ask(site, SUMMARY, run_id=run_id)).has_status(200)
    for _ in range(QuestionCounter.most_per_visitor - 1):
        Verify.response(ask(site, QUESTION)).has_status(200)

    Verify.response(ask(site, QUESTION)).has_status(429)
    Verify.response(ask(site, SUMMARY, run_id=run_id)).has_status(200)


def test_the_whole_site_has_a_daily_limit(tables: PostgresDatabase) -> None:
    """All visitors together have a daily limit too, which also stops a new visitor."""
    counter = QuestionCounter(tables, "made-up", OLD_DAY)
    for number in range(QuestionCounter.most_per_day):
        counter.count(f"visitor {number // 5}")

    with pytest.raises(TooManyQuestionsError):
        counter.count("a new visitor")


@pytest.fixture
def parallel_day(database_url: str) -> Iterator[str]:
    """Let several connections count on a day long ago, and remove it afterwards."""
    with PostgresDatabase(database_url) as own:
        Schema(own).update()
        own.execute(FORGET_OLD_DAY, [PARALLEL_DAY])
    yield database_url
    with PostgresDatabase(database_url) as own:
        own.execute(FORGET_OLD_DAY, [PARALLEL_DAY])


def test_the_limit_holds_for_questions_at_the_same_time(parallel_day: str) -> None:
    """Questions that arrive at the same moment cannot get past the limit."""

    def is_allowed(_: int) -> bool:
        try:
            with PostgresDatabase(parallel_day) as own:
                QuestionCounter(own, "made-up", PARALLEL_DAY).count("one visitor")
        except TooManyQuestionsError:
            return False
        return True

    with ThreadPoolExecutor(8) as pool:
        allowed = list(pool.map(is_allowed, range(QuestionCounter.most_per_visitor + 6)))
    Verify.value(sum(allowed)).equals(QuestionCounter.most_per_visitor)


def test_stored_visitors_cannot_be_followed_or_guessed(tables: PostgresDatabase) -> None:
    """One visitor is stored as another text with every key and on every day."""
    next_day = OLD_DAY + timedelta(days=1)
    for key, day in (("one key", OLD_DAY), ("another key", OLD_DAY), ("one key", next_day)):
        QuestionCounter(tables, key, day).count(VISITORS[0])

    stored = {row.text for row in tables.rows(TextRow, VISITOR_ROWS, [OLD_DAY])}
    # Three different texts for one visitor, and the row of the whole site.
    Verify.value(len(stored)).equals(4)


def test_addresses_are_not_stored_and_soon_forgotten(
    site: ServerClient, tables: PostgresDatabase
) -> None:
    """A visitor's address is not stored as it is, and the counts of old days are removed.

    Flow: add an old count, ask a question, look at what is stored, then run the health check.
    """
    tables.execute(OLD_ROW, [OLD_DAY])
    ask(site, QUESTION)
    visitors = [row.text for row in tables.rows(TextRow, VISITOR_ROWS, [OLD_DAY])]
    Verify.value(len(visitors)).equals(3)
    Verify.items(" ".join(visitors)).excludes(VISITORS[0])

    # The regular health check removes the old day.
    health = site.send(ServerRequest(method="GET", path=ServerPath.HEALTH))

    Verify.response(health).has_status(200).fits(Health)
    Verify.value(len(tables.rows(TextRow, VISITOR_ROWS, [OLD_DAY]))).equals(2)


def test_a_failing_ai_is_reported_and_nothing_is_saved(
    site: ServerClient, writer: FakeAnswerWriter
) -> None:
    """When the AI fails, the visitor is told, and the next question asks it again."""
    run_id = add(site)
    writer.answer = None
    failed = ask(site, SUMMARY, run_id=run_id)
    Verify.response(failed).has_status(503)
    Verify.value(failed.json(), Check.ANSWER).equals({"detail": ServerMessage.NO_ANSWER})

    writer.answer = ANSWER
    Verify.response(ask(site, SUMMARY, run_id=run_id)).has_status(200)


def test_without_a_key_there_is_no_assistant(server: ServerClient) -> None:
    """A server without a key for the AI refuses questions."""
    Verify.response(ask(server, QUESTION)).has_status(503)


@pytest.mark.parametrize("question", INVALID_QUESTIONS, ids=str)
def test_invalid_questions_are_refused(
    site: ServerClient, writer: FakeAnswerWriter, question: dict[str, Json]
) -> None:
    """An invalid question is refused before the AI is asked."""
    Verify.response(ask(site, question)).has_status(422)
    Verify.value(writer.asked).equals([])


def test_unknown_runs_and_results_cost_nothing(
    site: ServerClient, writer: FakeAnswerWriter
) -> None:
    """A question about an unknown run or result is refused before the AI is asked."""
    Verify.response(ask(site, SUMMARY, run_id=2_000_000_000)).has_status(404)
    Verify.response(ask(site, {**CAUSE, "result": 99}, run_id=add(site))).has_status(404)
    Verify.value(writer.asked).equals([])
    # An unknown record is left out, and the question itself is still answered.
    Verify.response(ask(site, {**QUESTION, "record_id": "TC-NONE"})).has_status(200)
    Verify.value(writer.asked[0][2]).equals(QUESTION_TEXT)
