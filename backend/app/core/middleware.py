from collections.abc import Callable
from uuid import uuid4

from fastapi import Request, Response
from starlette.middleware.base import BaseHTTPMiddleware

from app.core.logging import trace_id_var


class TraceAndSecurityHeadersMiddleware(BaseHTTPMiddleware):
    async def dispatch(self, request: Request, call_next: Callable) -> Response:
        incoming_trace = request.headers.get("X-Trace-Id") or str(uuid4())
        token = trace_id_var.set(incoming_trace)
        try:
            response = await call_next(request)
        finally:
            trace_id_var.reset(token)

        response.headers["X-Trace-Id"] = incoming_trace
        response.headers["X-Content-Type-Options"] = "nosniff"
        response.headers["X-Frame-Options"] = "DENY"
        response.headers["Referrer-Policy"] = "strict-origin-when-cross-origin"
        return response
