"""Fábrica da aplicação FastAPI: API JSON e web operacional Jinja2 no mesmo serviço (ADR-019)."""

from pathlib import Path

from fastapi import FastAPI, Request
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse, RedirectResponse, Response
from fastapi.staticfiles import StaticFiles
from starlette.middleware.base import BaseHTTPMiddleware, RequestResponseEndpoint

from maximolock.api import routes_admin, routes_core
from maximolock.api.deps import AppContext
from maximolock.config import Settings, load_settings
from maximolock.domain.errors import ConflictDetected, DomainError, Forbidden, NotFound, ValidationFailed
from maximolock.infra.db import Database
from maximolock.infra.evidence_store import EvidenceStore
from maximolock.infra.security import GrantSigner
from maximolock.web import routes_admin_web, routes_auth_web, routes_cards_web, routes_record_web
from maximolock.web.common import LoginRequired, render

STATIC = Path(__file__).parent / "web" / "static"
CSP = ("default-src 'self'; img-src 'self' blob: data:; style-src 'self'; script-src 'self'; "
       "font-src 'self'; connect-src 'self'; frame-ancestors 'none'; form-action 'self'; base-uri 'none'")


class SecurityHeaders(BaseHTTPMiddleware):
    def __init__(self, app: object, secure: bool) -> None:
        super().__init__(app)  # type: ignore[arg-type]
        self.secure = secure

    async def dispatch(self, request: Request, call_next: RequestResponseEndpoint) -> Response:
        response = await call_next(request)
        response.headers["Content-Security-Policy"] = CSP
        response.headers["X-Content-Type-Options"] = "nosniff"
        response.headers["X-Frame-Options"] = "DENY"
        response.headers["Referrer-Policy"] = "no-referrer"
        if request.url.path.startswith("/api/") or "text/html" in response.headers.get("content-type", ""):
            response.headers.setdefault("Cache-Control", "no-store")
        if self.secure:
            response.headers["Strict-Transport-Security"] = "max-age=31536000"
        return response


def _status(exc: DomainError) -> int:
    for cls, code in ((ValidationFailed, 422), (Forbidden, 403), (ConflictDetected, 409), (NotFound, 404)):
        if isinstance(exc, cls):
            return code
    return 400


def create_app(settings: Settings | None = None) -> FastAPI:
    settings = settings or load_settings()
    app = FastAPI(title="Maximo Lock API", version="1.0.0", docs_url=None, redoc_url=None,
                  openapi_url="/api/v1/openapi.json")
    app.state.ctx = AppContext(
        settings=settings, db=Database(settings.database_url),
        evidence=EvidenceStore(settings.evidence_dir, settings.evidence_key),
        uploads=EvidenceStore(settings.upload_dir, settings.upload_key),
        signer=GrantSigner(settings.grant_key_seed))

    @app.exception_handler(LoginRequired)
    async def login_required(_: Request, __: LoginRequired) -> Response:
        return RedirectResponse("/web/login", status_code=303)

    @app.exception_handler(DomainError)
    async def domain_error(request: Request, exc: DomainError) -> Response:
        if request.url.path.startswith("/web"):
            return render(request, "erro.html", None, _status(exc), message=exc.message)
        return JSONResponse({"detail": {"errorCode": exc.code, "message": exc.message, "fields": exc.fields}},
                            status_code=_status(exc))

    @app.exception_handler(RequestValidationError)
    async def schema_error(_: Request, exc: RequestValidationError) -> JSONResponse:
        fields = [".".join(str(p) for p in e.get("loc", [])) for e in exc.errors()]
        return JSONResponse({"detail": {"errorCode": "ESQUEMA_INVALIDO", "message": "requisição inválida",
                                        "fields": fields}}, status_code=422)

    app.add_middleware(SecurityHeaders, secure=settings.cookie_secure)
    app.include_router(routes_core.router)
    app.include_router(routes_admin.router)
    for module in (routes_auth_web, routes_record_web, routes_cards_web, routes_admin_web):
        app.include_router(module.router)
    @app.get("/", include_in_schema=False)
    def root() -> RedirectResponse:
        return RedirectResponse("/web", status_code=303)

    app.mount("/static", StaticFiles(directory=STATIC), name="static")
    return app
