import random
import time
from collections.abc import Callable
from typing import TypeVar


T = TypeVar("T")


def with_exponential_backoff(
    operation: Callable[[], T],
    *,
    max_attempts: int = 4,
    initial_delay: float = 1.0,
    max_delay: float = 8.0,
) -> T:
    """
    Run an external API operation with bounded exponential backoff.

    Retries only errors that look transient, such as rate limits,
    resource exhaustion, timeouts, or temporary server failures.
    """
    delay = initial_delay

    for attempt in range(1, max_attempts + 1):
        try:
            return operation()

        except Exception as exc:
            message = str(exc).lower()

            transient = any(
                marker in message
                for marker in (
                    "429",
                    "rate limit",
                    "ratelimit",
                    "resource_exhausted",
                    "resource exhausted",
                    "timeout",
                    "timed out",
                    "503",
                    "service unavailable",
                    "temporarily unavailable",
                )
            )

            if not transient or attempt == max_attempts:
                raise

            # Small jitter prevents parallel branches from retrying
            # at exactly the same moment.
            sleep_for = min(
                max_delay,
                delay + random.uniform(0, delay * 0.25),
            )

            time.sleep(sleep_for)
            delay = min(max_delay, delay * 2)

    raise RuntimeError("Retry loop exited unexpectedly.")