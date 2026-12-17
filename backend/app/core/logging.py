"""Журналирование HTTP-запросов через уже настроенный логгер Uvicorn."""

import logging
from time import perf_counter

from fastapi import Request
from starlette.middleware.base import RequestResponseEndpoint
from starlette.responses import Response

from app.core.config import settings


logger = logging.getLogger("uvicorn.error.internship_tracker")
logger.setLevel(settings.log_level)


async def log_requests(request: Request, call_next: RequestResponseEndpoint) -> Response:
    """Записывает метод, шаблон маршрута, статус ответа и время обработки."""
    started = perf_counter()
    status_code = 500
    try:
        response = await call_next(request)
        status_code = response.status_code
        return response
    finally:
        # Не записываем query string, тело или пользовательские заголовки.
        route = request.scope.get("route")
        route_path = getattr(route, "path", "<unmatched>")
        logger.info(
            "method=%s route=%s status=%s duration_ms=%.2f",
            request.method,
            route_path,
            status_code,
            (perf_counter() - started) * 1000,
        )
