"""Starts the server online."""

import os

from test_runner.server.online import OnlineServer

app = OnlineServer(os.environ).app()
