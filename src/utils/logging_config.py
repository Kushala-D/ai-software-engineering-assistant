import contextvars
import json
import logging
import os

request_id_context = contextvars.ContextVar(
    "request_id",
    default=None,
)


class RequestContextFilter(logging.Filter):
    """Add the current request ID to log records."""

    def filter(self, record):
        record.request_id = request_id_context.get()
        return True


class JsonFormatter(logging.Formatter):
    """Format log records as JSON."""

    def format(self, record):
        log_data = {
            "timestamp": self.formatTime(
                record,
                "%Y-%m-%dT%H:%M:%S",
            ),
            "level": record.levelname,
            "logger": record.name,
            "message": record.getMessage(),
        }

        for field in (
            "request_id",
            "method",
            "path",
            "status_code",
            "duration_ms",
        ):
            value = getattr(record, field, None)

            if value is not None:
                log_data[field] = value

        if record.exc_info:
            log_data["exception"] = self.formatException(
                record.exc_info
            )

        return json.dumps(log_data)


def setup_logging():
    """Configure centralized application logging."""

    log_level = os.getenv("LOG_LEVEL", "INFO").upper()

    handler = logging.StreamHandler()
    handler.setFormatter(JsonFormatter())
    handler.addFilter(RequestContextFilter())

    root_logger = logging.getLogger()
    root_logger.setLevel(
        getattr(logging, log_level, logging.INFO)
    )

    if not root_logger.handlers:
        root_logger.addHandler(handler)
    else:
        for existing_handler in root_logger.handlers:
            existing_handler.setFormatter(JsonFormatter())

            if not any(
                isinstance(existing_filter, RequestContextFilter)
                for existing_filter in existing_handler.filters
            ):
                existing_handler.addFilter(RequestContextFilter())