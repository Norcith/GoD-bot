import logging
import sys

from loguru import logger

logger.remove()
logger.level("ALERT", 35, "<red><bold>")
logger.add(sys.stderr, level=20)
# logger.add(test, level=30, format="{message}", enqueue=True)


class DiscordToLoguru(logging.Handler):
    """AI black magic W"""

    def emit(self, record: logging.LogRecord):
        logger.patch(
            lambda r: r.update(
                name=record.name,
                function=record.funcName,
                line=record.lineno,
            )
        ).opt(exception=record.exc_info).log(record.levelname, record.getMessage())
