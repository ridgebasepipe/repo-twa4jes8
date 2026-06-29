import pytest

from src.utils.retry import retry_operation


class TestRetryOperation:
    def test_succeeds_first_try(self):
        result = retry_operation(lambda: 42, max_retries=3, delay=0.01)
        assert result == 42

    def test_succeeds_after_failures(self):
        call_count = 0

        def flaky():
            nonlocal call_count
            call_count += 1
            if call_count < 3:
                raise ValueError("not yet")
            return "done"

        result = retry_operation(flaky, max_retries=3, delay=0.01)
        assert result == "done"
        assert call_count == 3

    def test_raises_after_max_retries(self):
        def always_fail():
            raise RuntimeError("permanent failure")

        with pytest.raises(RuntimeError, match="permanent failure"):
            retry_operation(always_fail, max_retries=2, delay=0.01)
