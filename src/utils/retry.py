import logging
import time


logger = logging.getLogger(__name__)


def retry_operation(func, max_retries=3, delay=1.0):
    last_exception = None
    for attempt in range(max_retries):
        try:
            return func()
        except Exception as e:
            last_exception = e
            logger.warning(
                "Attempt %d/%d failed: %s", attempt + 1, max_retries, str(e)
            )
            if attempt < max_retries - 1:
                time.sleep(delay * (2**attempt))
    raise last_exception
