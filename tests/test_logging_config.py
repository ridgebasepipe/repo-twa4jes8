import logging

from src.utils.logging_config import get_logger


class TestGetLogger:
    def test_returns_logger(self):
        logger = get_logger("test_module")
        assert isinstance(logger, logging.Logger)
        assert logger.name == "test_module"
        assert logger.level == logging.INFO

    def test_has_handler(self):
        logger = get_logger("test_module_2")
        assert len(logger.handlers) >= 1

    def test_no_duplicate_handlers(self):
        logger = get_logger("test_module_3")
        handler_count = len(logger.handlers)
        get_logger("test_module_3")
        assert len(logger.handlers) == handler_count
