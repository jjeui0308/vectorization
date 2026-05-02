import logging
import os
from enum import Enum as PyEnum

logger = logging.getLogger('core-ai-svr')
log_level = os.getenv("LOG_LEVEL", "INFO").upper()
logger.setLevel(log_level)

COLORS = {
    "RESET": "\033[0m",
    "RED": "\033[31m",
    "GREEN": "\033[32m",
    "YELLOW": "\033[33m",
    "BLUE": "\033[34m",
    "BRIGHT_RED": "\033[91m",
}


class LogEventType(PyEnum):
    TASK_START = "🔥🔥🔥🔥🔥🔥🔥🔥🔥🔥"
    TASK_SUCCESS = "✅✅✅✅✅✅✅✅✅✅"
    TASK_ACTIVITY = "🚀🚀🚀🚀🚀🚀🚀🚀🚀🚀"
    TASK_FAILURE = "😭😭😭😭😭😭😭😭😭😭"
    TASK_ERROR = "❌❌❌❌❌❌❌❌❌❌"


EVENT_COLORS = {
    LogEventType.TASK_START: COLORS["YELLOW"],
    LogEventType.TASK_SUCCESS: COLORS["GREEN"],
    LogEventType.TASK_ACTIVITY: COLORS["BLUE"],
    LogEventType.TASK_FAILURE: COLORS["RED"],
    LogEventType.TASK_ERROR: COLORS["BRIGHT_RED"],
}


class ColoredFormatter(logging.Formatter):

    def format(self, record):
        msg = super().format(record)
        event_type = getattr(record, 'event_type', LogEventType.TASK_ACTIVITY)
        color = EVENT_COLORS.get(event_type, COLORS["RESET"])
        return f"{color}{msg}{COLORS['RESET']}"


if not logger.hasHandlers():
    console_handler = logging.StreamHandler()
    console_handler.setLevel(log_level)
    formatter = ColoredFormatter(
        "[%(asctime)s] - %(name)s - %(levelname)s - [%(filename)s:%(lineno)d - %(funcName)s()] - %(message)s"
    )
    console_handler.setFormatter(formatter)
    logger.addHandler(console_handler)


def logTask(message: str,
            event_type: LogEventType = LogEventType.TASK_ACTIVITY):
    if os.getenv("ENV") == "production" or os.getenv("ENV") == "development":
        return

    logger.info(f"{event_type.value}\n {message}",
                extra={"event_type": event_type})
