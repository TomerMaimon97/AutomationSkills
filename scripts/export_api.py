"""Write the description of the Test Runner API, from which the website's types are made."""

import json
import sys
from pathlib import Path

from resources.names import ENCODING, LOCAL_HOSTS
from test_runner.server.local import LocalServer

if __name__ == "__main__":
    # Nothing connects to this address; the server only has to be built.
    app = LocalServer(f"host={min(LOCAL_HOSTS)}").app()
    text = json.dumps(app.openapi(), indent=2, sort_keys=True) + "\n"
    Path(sys.argv[1]).write_text(text, encoding=ENCODING, newline="\n")
