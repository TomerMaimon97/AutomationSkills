"""Create or update the Test Runner tables in the database at ``DATABASE_URL``."""

import os
import sys

from resources.messages import ScriptMessage, ServerMessage
from resources.names import EnvironmentVariable
from test_runner.server.storage.schema import Schema
from utilities.integrations.postgres_utils.postgres_database import PostgresDatabase

if __name__ == "__main__":
    address = os.environ.get(EnvironmentVariable.DATABASE_URL)
    if not address:
        sys.exit(ServerMessage.MISSING.format(name=EnvironmentVariable.DATABASE_URL))
    with PostgresDatabase(address) as connection:
        print(ScriptMessage.SCHEMA_UPDATED.format(count=Schema(connection).update()))
