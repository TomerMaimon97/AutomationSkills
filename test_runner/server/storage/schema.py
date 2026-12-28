"""The database tables. Run with ``uv run python -m src.scripts.update_database``."""

from typing import Final, LiteralString

from test_runner.server.types.record import NumberRow
from utilities.integrations.postgres_utils.postgres_database import PostgresDatabase

# Two updates at the same time wait for each other. The number only has to be our own.
LOCK: Final = "SELECT pg_advisory_xact_lock(7302028)"
CREATE_SCHEMA: Final = "CREATE SCHEMA IF NOT EXISTS test_runner"
CREATE_CHANGES: Final = """
CREATE TABLE IF NOT EXISTS test_runner.schema_changes (
    number integer PRIMARY KEY,
    applied_at timestamptz NOT NULL DEFAULT now()
)"""
LAST_CHANGE: Final = """
SELECT coalesce(max(number), 0) AS number FROM test_runner.schema_changes"""
SAVE_CHANGE: Final = "INSERT INTO test_runner.schema_changes (number) VALUES (%s)"

# Add new changes at the end. Never edit one that has been applied.
CHANGES: Final[tuple[tuple[LiteralString, ...], ...]] = (
    (
        "CREATE SEQUENCE test_runner.case_number",
        "CREATE SEQUENCE test_runner.bug_number",
        """
        CREATE TABLE test_runner.records (
            id text PRIMARY KEY CHECK (id ~ '^[A-Z][A-Z0-9-]{0,39}$'),
            kind text NOT NULL CHECK (kind IN ('case', 'bug')),
            content jsonb NOT NULL,
            linked_test text,
            version integer NOT NULL DEFAULT 1,
            created_at timestamptz NOT NULL DEFAULT now(),
            created_by text NOT NULL,
            updated_at timestamptz NOT NULL DEFAULT now(),
            updated_by text NOT NULL
        )""",
        """
        CREATE TABLE test_runner.record_versions (
            record_id text NOT NULL REFERENCES test_runner.records,
            version integer NOT NULL,
            content jsonb NOT NULL,
            author text NOT NULL,
            saved_at timestamptz NOT NULL DEFAULT now(),
            PRIMARY KEY (record_id, version)
        )""",
        # Without a policy, only the tables' owner can read them.
        "ALTER TABLE test_runner.schema_changes ENABLE ROW LEVEL SECURITY",
        "ALTER TABLE test_runner.records ENABLE ROW LEVEL SECURITY",
        "ALTER TABLE test_runner.record_versions ENABLE ROW LEVEL SECURITY",
    ),
    (
        """
        CREATE TABLE test_runner.runs (
            id integer PRIMARY KEY GENERATED ALWAYS AS IDENTITY,
            site text NOT NULL,
            environment text NOT NULL,
            commit text NOT NULL,
            started_at timestamptz NOT NULL,
            finished_at timestamptz NOT NULL,
            counts jsonb NOT NULL,
            UNIQUE (site, environment, started_at)
        )""",
        """
        CREATE TABLE test_runner.run_results (
            run_id integer NOT NULL REFERENCES test_runner.runs,
            position integer NOT NULL,
            content jsonb NOT NULL,
            case_id text GENERATED ALWAYS AS (content->>'case_id') STORED,
            PRIMARY KEY (run_id, position)
        )""",
        "CREATE INDEX run_results_case ON test_runner.run_results (case_id)",
        "ALTER TABLE test_runner.runs ENABLE ROW LEVEL SECURITY",
        "ALTER TABLE test_runner.run_results ENABLE ROW LEVEL SECURITY",
    ),
    (
        """
        CREATE TABLE test_runner.assistant_answers (
            run_id integer NOT NULL REFERENCES test_runner.runs,
            topic text NOT NULL,
            result integer NOT NULL,
            answer text NOT NULL,
            saved_at timestamptz NOT NULL DEFAULT now(),
            PRIMARY KEY (run_id, topic, result)
        )""",
        """
        CREATE TABLE test_runner.assistant_questions (
            day date NOT NULL,
            visitor text NOT NULL,
            number integer NOT NULL,
            PRIMARY KEY (day, visitor)
        )""",
        "ALTER TABLE test_runner.assistant_answers ENABLE ROW LEVEL SECURITY",
        "ALTER TABLE test_runner.assistant_questions ENABLE ROW LEVEL SECURITY",
    ),
    ("ALTER TABLE test_runner.assistant_answers ADD COLUMN basis text NOT NULL DEFAULT ''",),
    (
        # The server's own user can do only what the site does. It cannot delete records or
        # change history or tables. Online it gets a password; without one it cannot connect.
        """
        DO $$ BEGIN
            CREATE ROLE test_runner_server NOLOGIN;
        EXCEPTION WHEN duplicate_object THEN NULL;
        END $$""",
        "GRANT USAGE ON SCHEMA test_runner TO test_runner_server",
        "GRANT USAGE ON ALL SEQUENCES IN SCHEMA test_runner TO test_runner_server",
        "GRANT SELECT, INSERT, UPDATE ON test_runner.records TO test_runner_server",
        "GRANT SELECT, INSERT ON test_runner.record_versions TO test_runner_server",
        "GRANT SELECT, INSERT ON test_runner.runs TO test_runner_server",
        "GRANT SELECT, INSERT ON test_runner.run_results TO test_runner_server",
        "GRANT SELECT, INSERT, UPDATE ON test_runner.assistant_answers TO test_runner_server",
        """
        GRANT SELECT, INSERT, UPDATE, DELETE ON test_runner.assistant_questions
        TO test_runner_server""",
        "CREATE POLICY server ON test_runner.records TO test_runner_server USING (true)",
        "CREATE POLICY server ON test_runner.record_versions TO test_runner_server USING (true)",
        "CREATE POLICY server ON test_runner.runs TO test_runner_server USING (true)",
        "CREATE POLICY server ON test_runner.run_results TO test_runner_server USING (true)",
        "CREATE POLICY server ON test_runner.assistant_answers TO test_runner_server USING (true)",
        """
        CREATE POLICY server ON test_runner.assistant_questions
        TO test_runner_server USING (true)""",
    ),
)


class Schema:
    """Creates the tables, and later changes them, one numbered step at a time."""

    def __init__(self, database: PostgresDatabase) -> None:
        self._database = database

    def update(self) -> int:
        """Apply the changes that are missing, and return how many there were."""
        for statement in (LOCK, CREATE_SCHEMA, CREATE_CHANGES):
            self._database.execute(statement)
        [last] = self._database.rows(NumberRow, LAST_CHANGE)
        for number, change in enumerate(CHANGES[last.number :], start=last.number + 1):
            for statement in change:
                self._database.execute(statement)
            self._database.execute(SAVE_CHANGE, [number])
        return len(CHANGES) - last.number
