import logging
from contextlib import asynccontextmanager
from time import perf_counter
from uuid import uuid4

from fastapi import FastAPI, Request, Response

import app.api.v1.applications as applications_api
import app.api.v1.auth as auth_api
import app.api.v1.courses as courses_api
import app.api.v1.lessons as lessons_api
import app.api.v1.payments as payments_api
import app.api.v1.persons as persons_api
import app.api.v1.predicates as predicates_api
import app.api.v1.roles as roles_api
import app.api.v1.runtime as runtime_api
import app.api.v1.templates as templates_api
import app.api.v1.template_catalog as template_catalog_api
from app.core.logging_config import request_id_var, setup_logger
from app.db.init import init_db

setup_logger()
logger = logging.getLogger()


@asynccontextmanager
async def lifespan(_: FastAPI):
    await init_db()
    yield


app = FastAPI(title="learning-orchestrator-api", lifespan=lifespan)

app.include_router(auth_api.router)
app.include_router(persons_api.router)
app.include_router(roles_api.router)
app.include_router(courses_api.router)
app.include_router(applications_api.router)
app.include_router(lessons_api.router)
app.include_router(payments_api.router)
app.include_router(templates_api.router)
app.include_router(template_catalog_api.states_router)
app.include_router(template_catalog_api.decisions_router)
app.include_router(predicates_api.router)
app.include_router(runtime_api.instances_router)
app.include_router(runtime_api.actions_router)


@app.middleware("http")
async def add_request_id_middlware(request: Request, call_next):
    request_id = uuid4().hex
    token = request_id_var.set(request_id)
    started_at = perf_counter()

    try:
        logger.info(
            "Начало выполнения запроса: %s, %s", request.url.path, request.method
        )
        response: Response = await call_next(request)
    except Exception:
        duration_ms = perf_counter() - started_at
        logger.info("Запрос был прерван с необработанным исключением: %.1f", duration_ms)
        raise
    else:
        duration_ms = perf_counter() - started_at
        response.headers["X-Request-ID"] = request_id
        logger.info("Запрос завершен: %s, %.1f", response.status_code, duration_ms)
        return response
    finally:
        request_id_var.reset(token)
