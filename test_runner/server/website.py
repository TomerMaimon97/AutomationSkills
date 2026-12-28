"""Serves the built website on this computer, with the headers that it has online."""

import json
from pathlib import Path
from typing import Final

from starlette.exceptions import HTTPException
from starlette.responses import FileResponse, Response
from starlette.staticfiles import StaticFiles
from starlette.types import Scope

from resources.names import ENCODING, INDEX_PAGE

ROOT: Final = Path(__file__).resolve().parents[2]
BUILT_SITE: Final = ROOT / "test_runner" / "web" / "dist"
ONLINE_SETTINGS: Final = ROOT / "vercel.json"
API: Final = "api"


class Website(StaticFiles):
    """The website's files. Any other address opens the site, which shows the right page."""

    def __init__(self, folder: Path = BUILT_SITE) -> None:
        super().__init__(directory=folder, check_dir=False, html=True)
        self._index = folder / INDEX_PAGE
        settings = json.loads(ONLINE_SETTINGS.read_text(encoding=ENCODING))
        [rule] = settings["headers"]
        self._headers = {header["key"]: header["value"] for header in rule["headers"]}

    async def get_response(self, path: str, scope: Scope) -> Response:
        """Return a file, or the site itself when there is none with this name."""
        try:
            response = await super().get_response(path, scope)
        except HTTPException as error:
            if error.status_code != 404 or Path(path).parts[:1] == (API,):  # noqa: PLR2004
                raise
            response = FileResponse(self._index)
        response.headers.update(self._headers)
        return response
