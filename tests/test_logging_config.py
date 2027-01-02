import json
import logging

from src.utils.logging_config import JsonFormatter


def test_json_formatter_includes_basic_fields():
    record = logging.LogRecord(
        name="test_logger",
        level=logging.INFO,
        pathname="test.py",
        lineno=10,
        msg="Test log message",
        args=(),
        exc_info=None,
    )

    formatter = JsonFormatter()
    result = json.loads(formatter.format(record))

    assert result["level"] == "INFO"
    assert result["logger"] == "test_logger"
    assert result["message"] == "Test log message"
    assert "timestamp" in result


def test_json_formatter_includes_request_metadata():
    record = logging.LogRecord(
        name="test_logger",
        level=logging.INFO,
        pathname="test.py",
        lineno=10,
        msg="HTTP request processed",
        args=(),
        exc_info=None,
    )

    record.method = "GET"
    record.path = "/health"
    record.status_code = 200
    record.duration_ms = 12.5

    formatter = JsonFormatter()
    result = json.loads(formatter.format(record))

    assert result["method"] == "GET"
    assert result["path"] == "/health"
    assert result["status_code"] == 200
    assert result["duration_ms"] == 12.5