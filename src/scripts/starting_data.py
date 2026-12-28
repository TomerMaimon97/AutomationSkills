"""Reads and writes the file of test cases and bugs that a new database starts with."""

from pathlib import Path
from typing import Final

import yaml
from pydantic import TypeAdapter

from resources.names import ENCODING, FileName, Folder
from src.scripts.case_scanner import ROOT
from test_runner.server.types.starting_records import StartingRecords

LINE_LENGTH: Final = 100


class StartingData:
    """The file in ``resources``, which keeps a copy of the records in Git."""

    def __init__(self, path: Path = ROOT / Folder.RESOURCES / FileName.STARTING_DATA) -> None:
        self.path = path
        self._records = TypeAdapter(StartingRecords)

    def read(self) -> StartingRecords:
        """Return the records in the file, checked like those that people enter."""
        return self._records.validate_python(yaml.safe_load(self.path.read_text(encoding=ENCODING)))

    def write(self, records: StartingRecords) -> None:
        """Replace the file. Fields with their usual value are left out."""
        content = self._records.dump_python(records, mode="json", exclude_defaults=True)
        text = yaml.safe_dump(content, sort_keys=False, allow_unicode=True, width=LINE_LENGTH)
        self.path.write_text(text, encoding=ENCODING, newline="\n")
