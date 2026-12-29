"""The tools that an AI agent gets."""

from collections.abc import Callable
from contextlib import AbstractContextManager
from typing import Annotated

from pydantic import Field

from resources.messages import ServerMessage
from resources.names import EnvironmentName, SiteName
from test_runner.mcp.types.items import BugItem, CaseItem, ItemList
from test_runner.server.evidence import EvidenceCollector
from test_runner.server.storage.plans import PlanStore
from test_runner.server.storage.records import RecordNotFoundError, RecordStore
from test_runner.server.storage.runs import RunStore
from test_runner.server.types.assistant import AssistantQuestion, Topic
from test_runner.server.types.bugs_page import BugContent, BugFilter, BugStatus
from test_runner.server.types.cases_page import CaseContent, CaseFilter, Level
from test_runner.server.types.plans_page import Gap, PlanSummary
from test_runner.server.types.record import Author, Record, RecordKind
from test_runner.server.types.runs_page import RunFilter, RunList
from test_runner.server.types.text import Identifier, SearchText, Slug
from utilities.integrations.mcp_utils.mcp_server import McpServer
from utilities.integrations.postgres_utils.postgres_database import PostgresDatabase

PageNumber = Annotated[int, Field(ge=1, le=1000)]
RunId = Annotated[int, Field(ge=1, le=2_147_483_647)]


class AgentTools:
    """Reads and adds records like the website does, with the same checks and limits on length.

    An agent can add test cases and bugs, but not change, archive or delete any. The
    docstrings of the tools are what the agent reads about them.
    """

    def __init__(self, connect: Callable[[], AbstractContextManager[PostgresDatabase]]) -> None:
        self._connect = connect

    def add_to(self, server: McpServer) -> None:
        """Offer every tool."""
        for reader in (
            self.list_runs,
            self.read_run,
            self.list_test_plans,
            self.list_test_cases,
            self.read_test_case,
            self.list_bugs,
            self.read_bug,
            self.compare_runs,
            self.analyse_failure,
            self.find_gaps,
        ):
            server.add_reader(reader)
        server.add_writer(self.create_test_case)
        server.add_writer(self.create_bug)

    def list_runs(
        self,
        site: SiteName | None = None,
        environment: EnvironmentName | None = None,
        page: PageNumber = 1,
    ) -> RunList:
        """List test runs, newest first, with the number of results of each status."""
        with self._connect() as database:
            return RunStore(database).find(RunFilter(site=site, environment=environment, page=page))

    def read_run(self, run_id: RunId) -> str:
        """Show one run: every test that did not pass, and the bugs recorded for them."""
        return self._evidence(AssistantQuestion(topic=Topic.RUN_SUMMARY, run_id=run_id))

    def compare_runs(self, run_id: RunId) -> str:
        """Show what changed since the previous run of the same site and environment."""
        return self._evidence(AssistantQuestion(topic=Topic.RUN_CHANGES, run_id=run_id))

    def analyse_failure(self, run_id: RunId, case_id: Identifier) -> str:
        """Collect what is known about one test of a run, to find out why it failed.

        Returns its message and steps, its latest results, its test case and recorded bugs.
        """
        with self._connect() as database:
            results = RunStore(database).read(run_id).results
        # Failures come first, so a case with several tests gives the one that failed.
        found = [place for place, item in enumerate(results, 1) if item.case_id == case_id]
        if not found:
            raise RecordNotFoundError(ServerMessage.NOT_FOUND)
        return self._evidence(
            AssistantQuestion(topic=Topic.FAILURE_CAUSE, run_id=run_id, result=found[0])
        )

    def list_test_plans(self, site: SiteName | None = None) -> list[PlanSummary]:
        """List the test plans, with their cases and which of them are not automated."""
        with self._connect() as database:
            return PlanStore(database).plans(site)

    def find_gaps(self, site: SiteName | None = None) -> list[Gap]:
        """List the requirements that no automated test covers, and their test cases."""
        with self._connect() as database:
            return PlanStore(database).gaps(site)

    def list_test_cases(
        self,
        *,
        search: SearchText = "",
        site: SiteName | None = None,
        page_name: Slug | None = None,
        level: Level | None = None,
        page: PageNumber = 1,
    ) -> ItemList[CaseItem]:
        """List test cases by words in the title, site, page of the site or level."""
        filters = CaseFilter(search=search, site=site, page_name=page_name, level=level, page=page)
        with self._connect() as database:
            found = RecordStore(database, RecordKind.CASE, CaseContent).find(filters.as_search())
        items = tuple(
            CaseItem(
                id=record.id,
                title=record.content.title,
                site=record.content.site,
                page=record.content.page,
                level=record.content.level,
                status=record.content.status,
                is_automated=record.linked_test is not None,
            )
            for record in found.items
        )
        return ItemList(items=items, total=found.total, page=found.page, page_size=found.page_size)

    def read_test_case(self, case_id: Identifier) -> Record[CaseContent]:
        """Show one test case with its steps."""
        with self._connect() as database:
            return RecordStore(database, RecordKind.CASE, CaseContent).read(case_id)

    def list_bugs(  # noqa: PLR0913 - each filter is an argument that the agent sees
        self,
        *,
        search: SearchText = "",
        site: SiteName | None = None,
        page_name: Slug | None = None,
        status: BugStatus | None = None,
        test_case: Identifier | None = None,
        page: PageNumber = 1,
    ) -> ItemList[BugItem]:
        """List bugs by words in the title, site, page of the site, status or test case."""
        filters = BugFilter(
            search=search,
            site=site,
            page_name=page_name,
            status=status,
            test_case=test_case,
            page=page,
        )
        with self._connect() as database:
            found = RecordStore(database, RecordKind.BUG, BugContent).find(filters.as_search())
        items = tuple(
            BugItem(
                id=record.id,
                title=record.content.title,
                site=record.content.site,
                page=record.content.page,
                severity=record.content.severity,
                status=record.content.status,
                test_cases=record.content.test_cases,
            )
            for record in found.items
        )
        return ItemList(items=items, total=found.total, page=found.page, page_size=found.page_size)

    def read_bug(self, bug_id: Identifier) -> Record[BugContent]:
        """Show one bug with the steps to reproduce it."""
        with self._connect() as database:
            return RecordStore(database, RecordKind.BUG, BugContent).read(bug_id)

    def create_test_case(self, content: CaseContent) -> Record[CaseContent]:
        """Add a test case and return it with its new ID. Look for an existing one first."""
        with self._connect() as database:
            cases = RecordStore(database, RecordKind.CASE, CaseContent)
            return cases.create(content, Author.CLAUDE)

    def create_bug(self, content: BugContent) -> Record[BugContent]:
        """Add a bug and return it with its new ID. Look for an existing one first."""
        with self._connect() as database:
            return RecordStore(database, RecordKind.BUG, BugContent).create(content, Author.CLAUDE)

    def _evidence(self, question: AssistantQuestion) -> str:
        with self._connect() as database:
            return EvidenceCollector(database).collect(question)
