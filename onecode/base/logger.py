# SPDX-FileCopyrightText: 2023-2024 DeepLime <contact@deeplime.io>
# SPDX-License-Identifier: MIT

import logging
import os
import sys
from typing import Any, Dict, Optional, TextIO

from .enums import ConfigOption
from .project import Project
from .singleton import Singleton

LOGGER_NAME = "onecode"
"""Name of the Python logger that OneCode logs to."""

# Logger.info() and the other static methods sit between the caller and logging:
# stacklevel=2 makes the record point at the line that called Logger.info().
_STACKLEVEL = 2


def _use_color(stream: TextIO) -> bool:
    """
    Tell whether log lines written to the given stream should carry ANSI colours: only when the
    stream is a terminal and the `NO_COLOR` environment variable is not set (see no-color.org).

    Args:
        stream: Stream the console handler writes to.

    Returns:
        True to colour log lines.

    """
    if os.environ.get("NO_COLOR"):
        return False

    isatty = getattr(stream, "isatty", None)
    try:
        return bool(isatty is not None and isatty())
    except ValueError:  # pragma: no cover - closed stream
        return False


class ColoredFormatter(logging.Formatter):
    """
    Format log records as:

    ```bash
    timestamp [LEVEL] filename:line - message
    ```

    The timestamp is left out when `ConfigOption.LOGGER_TIMESTAMP` is False. With `color=True`,
    lines are coloured according to the log level:

    - `DEBUG` and `INFO`: grey
    - `WARNING`: yellow
    - `ERROR`: red
    - `CRITICAL`: bold red

    Args:
        color: True to colour the lines with ANSI codes.
        timestamp: True to start each line with the time of the record.

    """

    GREY = "\x1b[38;20m"
    YELLOW = "\x1b[33;20m"
    RED = "\x1b[31;20m"
    BOLD_RED = "\x1b[31;1m"
    RESET = "\x1b[0m"

    def __init__(
        self,
        color: bool = False,
        timestamp: bool = True
    ):
        fmt = "[%(levelname)s] %(filename)s:%(lineno)d - %(message)s"
        if timestamp:
            fmt = f"%(asctime)s {fmt}"

        super().__init__(fmt)
        self._color = color
        self._formatters: Dict[int, logging.Formatter] = {}

        if color:
            self._formatters = {
                level: logging.Formatter(f"{code}{fmt}{self.RESET}")
                for level, code in (
                    (logging.DEBUG, self.GREY),
                    (logging.INFO, self.GREY),
                    (logging.WARNING, self.YELLOW),
                    (logging.ERROR, self.RED),
                    (logging.CRITICAL, self.BOLD_RED),
                )
            }

    def format(
        self,
        record: logging.LogRecord
    ) -> str:
        """
        Format the given record.

        Args:
            record: Record passing through the formatter. See
                [Python logging](https://docs.python.org/3/library/logging.html#formatter-objects)
                for more info.

        Returns:
            The formatted text.

        """
        formatter = self._formatters.get(record.levelno)
        return formatter.format(record) if formatter is not None else super().format(record)


class Logger(metaclass=Singleton):
    """
    Single Logger object to handle Python logging within OneCode projects. All messages go to the
    Python logger named `"onecode"` (`onecode.LOGGER_NAME`), printed to the console at the `INFO`
    level by default. See [`set_level()`][onecode.base.logger.Logger.set_level] to change it.

    Use the static methods
    [`debug()`][onecode.base.logger.Logger.debug],
    [`info()`][onecode.base.logger.Logger.info],
    [`warning()`][onecode.base.logger.Logger.warning],
    [`error()`][onecode.base.logger.Logger.error],
    [`critical()`][onecode.base.logger.Logger.critical] and
    [`exception()`][onecode.base.logger.Logger.exception]
    to log your messages with the corresponding level. Each line names the file and line that
    logged it.

    Console lines are coloured only when the console is a terminal, and never when the
    `NO_COLOR` environment variable is set. You may add other logging handlers using
    [`add_handler()`][onecode.base.logger.Logger.add_handler], for instance to also write
    logs to a file.

    !!! example
        ```py
        import logging
        from onecode import Logger

        Logger().set_level(logging.DEBUG)

        Logger.debug("debug")
        Logger.info("info")
        Logger.warning("warning")
        Logger.error("error")
        Logger.critical("critical")
        ```

    """

    def __init__(self):
        self.reset()

    def reset(self) -> None:
        """
        Remove the handlers attached to the OneCode logger, then attach a single console handler
        writing to `stdout` with the [ColoredFormatter][onecode.ColoredFormatter], at the `INFO`
        level. The root logger and other loggers are left untouched.

        The timestamp setting (`ConfigOption.LOGGER_TIMESTAMP`) is read here, so call `reset()`
        again after changing it.

        """
        logger = logging.getLogger(LOGGER_NAME)
        for handler in list(logger.handlers):
            logger.removeHandler(handler)

        handler = logging.StreamHandler(sys.stdout)
        handler.setFormatter(ColoredFormatter(
            color=_use_color(sys.stdout),
            timestamp=bool(Project().get_config(ConfigOption.LOGGER_TIMESTAMP))
        ))

        logger.addHandler(handler)
        logger.propagate = False
        logger.setLevel(logging.INFO)

    def add_handler(
        self,
        handler: Optional[logging.Handler] = None
    ) -> None:
        """
        Add a handler to the OneCode logger, in addition to the console one.
        Nothing is done if handler is None.

        Args:
            handler: New handler to add.

        !!! example
            ```py
            import logging

            from onecode import Logger


            Logger().add_handler(logging.FileHandler("debug.log"))
            Logger.error('oops!')   # printed to the console and written to "debug.log"
            ```

        """
        if handler is not None:
            logging.getLogger(LOGGER_NAME).addHandler(handler)

    def set_level(
        self,
        level: int
    ) -> None:
        """
        Set the OneCode logger level. Default logging is INFO.

        Args:
            level: Numerical value to set the logging level to. See
                [logging levels](https://docs.python.org/3/library/logging.html#logging-levels) for
                more information.

        """
        logging.getLogger(LOGGER_NAME).setLevel(level)

    @staticmethod
    def debug(msg: Any, *args: Any) -> None:
        """
        Log a debug message.

        Args:
            msg: Message to log.
            *args: Arguments merged into `msg` with the `%` operator, as in Python logging.

        """
        logging.getLogger(LOGGER_NAME).debug(msg, *args, stacklevel=_STACKLEVEL)

    @staticmethod
    def info(msg: Any, *args: Any) -> None:
        """
        Log an info message.

        Args:
            msg: Message to log.
            *args: Arguments merged into `msg` with the `%` operator, as in Python logging.

        """
        logging.getLogger(LOGGER_NAME).info(msg, *args, stacklevel=_STACKLEVEL)

    @staticmethod
    def warning(msg: Any, *args: Any) -> None:
        """
        Log a warning message.

        Args:
            msg: Message to log.
            *args: Arguments merged into `msg` with the `%` operator, as in Python logging.

        """
        logging.getLogger(LOGGER_NAME).warning(msg, *args, stacklevel=_STACKLEVEL)

    @staticmethod
    def error(msg: Any, *args: Any) -> None:
        """
        Log an error message.

        Args:
            msg: Message to log.
            *args: Arguments merged into `msg` with the `%` operator, as in Python logging.

        """
        logging.getLogger(LOGGER_NAME).error(msg, *args, stacklevel=_STACKLEVEL)

    @staticmethod
    def critical(msg: Any, *args: Any) -> None:
        """
        Log a critical message.

        Args:
            msg: Message to log.
            *args: Arguments merged into `msg` with the `%` operator, as in Python logging.

        """
        logging.getLogger(LOGGER_NAME).critical(msg, *args, stacklevel=_STACKLEVEL)

    @staticmethod
    def exception(msg: Any, *args: Any) -> None:
        """
        Log an error message followed by the traceback of the exception being handled. Call it
        from an `except` block.

        Args:
            msg: Message to log.
            *args: Arguments merged into `msg` with the `%` operator, as in Python logging.

        !!! example
            ```py
            from onecode import Logger

            try:
                1 / 0
            except ZeroDivisionError:
                Logger.exception("Could not divide")
            ```

        """
        logging.getLogger(LOGGER_NAME).exception(msg, *args, stacklevel=_STACKLEVEL)
