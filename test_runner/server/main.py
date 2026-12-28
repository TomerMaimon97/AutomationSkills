"""Starts the server online."""

import os

from test_runner.server.online import OnlineServer
from utilities.logger import Logger

Logger.start()
app = OnlineServer(os.environ).app()
