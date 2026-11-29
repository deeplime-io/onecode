import logging
import os

import pytest

from onecode import LOGGER_NAME, Env, Logger, Mode, Project


@pytest.fixture(autouse=True)
def clear_project():
    if Env.ONECODE_PROJECT_DATA in os.environ:
        del os.environ[Env.ONECODE_PROJECT_DATA]
    Project().reset()
    Logger().reset()
    # let pytest's caplog see the records
    logging.getLogger(LOGGER_NAME).propagate = True
    Project().mode = Mode.EXECUTE
