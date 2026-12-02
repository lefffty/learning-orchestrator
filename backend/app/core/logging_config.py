import copy
import json
import logging
import os
from contextvars import ContextVar
from datetime import UTC, datetime
from logging import LogRecord

request_id_var: ContextVar[str] = ContextVar("request_id", default="-")

SERVICE_NAME = "learning-orchestrator-backend"
ENVIRONMENT = os.getenv("APP_ENV", "dev")


class ContextFilter(logging.Filter):
    def filter(self, record: LogRecord) -> bool | LogRecord:
        record = copy.copy(record)
        record.request_id = request_id_var.get()
        return record


class JSONFormatter(logging.Formatter):
    def format(self, record: logging.LogRecord) -> str:
        payload = {
            "datetime": datetime.fromtimestamp(record.created, tz=UTC).isoformat(),
            "level": record.levelname,
            "name": record.name,
            "user_id": getattr(record, "user_id", "-"),
            "request_id": getattr(record, "request_id", "-"),
            "message": record.getMessage(),
            "service": SERVICE_NAME,
            "environment": ENVIRONMENT,
        }

        if record.exc_info:
            payload["exception"] = self.formatException(record.exc_info)

        return json.dumps(payload, ensure_ascii=False, default=str)


def setup_logger():
    handler = logging.StreamHandler()
    handler.setFormatter(JSONFormatter())
    handler.addFilter(ContextFilter())

    logger = logging.getLogger()
    logger.setLevel(logging.INFO)
    logger.addHandler(handler)

    for name in (
        "uvicorn",
        "uvicorn.access",
        "uvicorn.error",
    ):
        uvicorn_logger = logging.getLogger(name)

        for uvicorn_handler in tuple(uvicorn_logger.handlers):
            uvicorn_logger.removeHandler(uvicorn_handler)

        uvicorn_logger.propagate = True

    for name in (
        "sqlalchemy",
        "sqlalchemy.engine.Engine",
        "sqlalchemy.pool.impl.AsyncAdaptedQueuePool",
        "sqlalchemy.orm",
        "sqlalchemy.dialects.postgresql",
        "sqlalchemy.orm.query.Query",
        "sqlalchemy.orm.mapper.Mapper",
        "sqlalchemy.orm.relationships.RelationshipProperty",
    ):
        sqlalchemy_logger = logging.getLogger(name)

        for sqlalchemy_handler in tuple(sqlalchemy_logger.handlers):
            sqlalchemy_logger.removeHandler(sqlalchemy_handler)

        sqlalchemy_logger.propagate = True

    for name in (
        "fastapi",
        "asyncio",
        "asyncpg.pool",
        "watchfiles.main",
        "watchfiles.watcher",
    ):
        other_logger = logging.getLogger(name)

        for other_handler in tuple(other_logger.handlers):
            other_logger.removeHandler(other_handler)

        other_logger.propagate = True
        other_logger.setLevel(logging.INFO)
