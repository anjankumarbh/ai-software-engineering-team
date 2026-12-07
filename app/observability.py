import logging
import time

from functools import wraps
from pathlib import Path


LOG_DIR = Path("logs")

LOG_DIR.mkdir(exist_ok=True)

LOG_FILE = LOG_DIR / "workflow.log"


logger = logging.getLogger("software_team")

logger.setLevel(logging.INFO)
logger.propagate = False


if not logger.handlers:

    formatter = logging.Formatter(
        "%(asctime)s | %(levelname)s | %(message)s"
    )

    file_handler = logging.FileHandler(
        LOG_FILE,
        encoding="utf-8"
    )

    file_handler.setFormatter(formatter)

    console_handler = logging.StreamHandler()

    console_handler.setFormatter(formatter)

    logger.addHandler(file_handler)
    logger.addHandler(console_handler)


def track_execution(func):

    @wraps(func)
    def wrapper(*args, **kwargs):

        operation_name = func.__name__

        logger.info(
            "%s started",
            operation_name
        )

        start_time = time.perf_counter()

        try:

            result = func(*args, **kwargs)

            duration = time.perf_counter() - start_time

            logger.info(
                "%s completed | duration=%.2fs",
                operation_name,
                duration
            )

            return result

        except Exception as error:

            duration = time.perf_counter() - start_time

            logger.error(
                "%s failed | duration=%.2fs | error_type=%s",
                operation_name,
                duration,
                type(error).__name__
            )

            raise

    return wrapper

def log_token_usage(agent_name: str, result: dict) -> dict:

    input_tokens = 0
    output_tokens = 0
    reported_calls = 0

    for message in result.get("messages", []):

        usage = getattr(
            message,
            "usage_metadata",
            None
        )

        if not usage:
            continue

        input_tokens += usage.get(
            "input_tokens", 0
        )

        output_tokens += usage.get(
            "output_tokens", 0
        )

        reported_calls += 1

    total_tokens = input_tokens + output_tokens

    if reported_calls:

        logger.info(
            "%s | input_tokens=%s | output_tokens=%s "
            "| total_tokens=%s | usage_messages=%s",
            agent_name,
            input_tokens,
            output_tokens,
            total_tokens,
            reported_calls
        )

    else:

        logger.warning(
            "%s | Token usage unavailable",
            agent_name
        )

    return {
        "input_tokens": input_tokens,
        "output_tokens": output_tokens,
        "total_tokens": total_tokens,
        "reported_calls": reported_calls
    }
