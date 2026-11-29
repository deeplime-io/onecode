import inspect
import io
import logging
import re

from onecode import LOGGER_NAME, ColoredFormatter, ConfigOption, Logger, Project
from onecode.base.logger import _use_color


def test_logger_debug(caplog):
    Logger().set_level(logging.DEBUG)
    with caplog.at_level(logging.DEBUG):
        Logger.debug("This is a debug")

    assert logging.DEBUG == caplog.record_tuples[0][1]
    assert "This is a debug" == caplog.record_tuples[0][2]


def test_logger_info(caplog):
    with caplog.at_level(logging.INFO):
        Logger.info("This is an info")
        Logger.warning("This is a warning")

    assert logging.INFO == caplog.record_tuples[0][1]
    assert "This is an info" == caplog.record_tuples[0][2]

    assert logging.WARNING == caplog.record_tuples[1][1]
    assert "This is a warning" == caplog.record_tuples[1][2]


def test_logger_warning(caplog):
    with caplog.at_level(logging.WARNING):
        Logger.warning("This is a warning")
        Logger.info("This is an info")

    assert logging.WARNING == caplog.record_tuples[0][1]
    assert "This is a warning" == caplog.record_tuples[0][2]
    assert len(caplog.record_tuples) == 1


def test_logger_error(caplog):
    with caplog.at_level(logging.ERROR):
        Logger.error("This is an error")
        Logger.warning("This is a warning")

    assert logging.ERROR == caplog.record_tuples[0][1]
    assert "This is an error" == caplog.record_tuples[0][2]
    assert len(caplog.record_tuples) == 1


def test_logger_critical(caplog):
    with caplog.at_level(logging.CRITICAL):
        Logger.critical("This is a critical error")
        Logger.error("This is an error")

    assert logging.CRITICAL == caplog.record_tuples[0][1]
    assert "This is a critical error" == caplog.record_tuples[0][2]
    assert len(caplog.record_tuples) == 1


def test_logger_level(caplog):
    with caplog.at_level(logging.DEBUG):
        Logger().set_level(logging.CRITICAL)

        Logger.debug("This is a debug")
        assert len(caplog.record_tuples) == 0

        Logger.info("This is an info")
        assert len(caplog.record_tuples) == 0

        Logger.warning("This is a warning")
        assert len(caplog.record_tuples) == 0

        Logger.error("This is an error")
        assert len(caplog.record_tuples) == 0

        Logger.critical("This is a critical error")
        assert logging.CRITICAL == caplog.record_tuples[0][1]
        assert "This is a critical error" == caplog.record_tuples[0][2]


class _LogHandler(logging.Handler):
    def __init__(self, formatter=None):
        logging.Handler.__init__(self)
        self.logs = []
        if formatter is not None:
            self.setFormatter(formatter)

    def emit(self, record):
        self.logs.append(self.format(record))


def test_add_handler_receives_logs():
    # a handler added to the OneCode logger gets the logs even though the OneCode logger
    # does not propagate to the root logger
    logging.getLogger(LOGGER_NAME).propagate = False
    handler = _LogHandler(ColoredFormatter(color=False, timestamp=False))

    Logger().add_handler(handler)
    Logger().add_handler(None)
    line = inspect.currentframe().f_lineno + 1
    Logger.info("Hello from OneCode!")

    assert handler.logs == [f"[INFO] test_logger.py:{line} - Hello from OneCode!"]


def test_log_format_timestamp():
    handler = _LogHandler(ColoredFormatter(color=False, timestamp=True))
    Logger().add_handler(handler)

    Logger.warning("Careful %s", "there")

    timestamp, rest = handler.logs[0].split(" [", 1)
    assert re.fullmatch(r"\d{4}-\d{2}-\d{2} \d{2}:\d{2}:\d{2},\d{3}", timestamp)
    assert re.fullmatch(r"WARNING\] test_logger\.py:\d+ - Careful there", rest)


def test_log_format_color():
    handler = _LogHandler(ColoredFormatter(color=True, timestamp=False))
    Logger().add_handler(handler)

    Logger.error("Red")
    Logger.critical("Bold red")

    assert handler.logs[0].startswith(ColoredFormatter.RED + "[ERROR] test_logger.py:")
    assert handler.logs[0].endswith(" - Red" + ColoredFormatter.RESET)
    assert handler.logs[1].startswith(ColoredFormatter.BOLD_RED + "[CRITICAL]")


def test_console_color(monkeypatch):
    class _Tty(io.StringIO):
        def isatty(self):
            return True

    monkeypatch.delenv("NO_COLOR", raising=False)
    assert _use_color(_Tty()) is True
    assert _use_color(io.StringIO()) is False

    monkeypatch.setenv("NO_COLOR", "1")
    assert _use_color(_Tty()) is False

    monkeypatch.setenv("NO_COLOR", "")
    assert _use_color(_Tty()) is True


def test_console_handler(capsys):
    Project().set_config(ConfigOption.LOGGER_TIMESTAMP, False)
    Logger().reset()
    logging.getLogger(LOGGER_NAME).propagate = False

    line = inspect.currentframe().f_lineno + 1
    Logger.info("To the console")

    # stdout is not a terminal here: no colour
    assert capsys.readouterr().out == f"[INFO] test_logger.py:{line} - To the console\n"


def test_reset_keeps_root_handlers():
    root = logging.getLogger()
    handler = _LogHandler()
    root.addHandler(handler)

    try:
        Logger().reset()
        assert handler in root.handlers
        assert len(logging.getLogger(LOGGER_NAME).handlers) == 1
    finally:
        root.removeHandler(handler)


def test_reset_removes_added_handlers():
    handler = _LogHandler()
    Logger().add_handler(handler)
    Logger().reset()

    Logger.info("Not for the handler")

    assert handler.logs == []
    assert logging.getLogger(LOGGER_NAME).level == logging.INFO


def test_logger_exception(caplog):
    with caplog.at_level(logging.ERROR):
        try:
            1 / 0
        except ZeroDivisionError:
            Logger.exception("Could not divide")

    record = caplog.records[0]
    assert record.levelno == logging.ERROR
    assert record.getMessage() == "Could not divide"
    assert record.exc_info[0] is ZeroDivisionError
    assert "ZeroDivisionError" in caplog.text
