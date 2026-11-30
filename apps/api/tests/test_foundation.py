import asyncio

from httpx import ASGITransport, AsyncClient, Response

from app.api.routes import health as health_route
from app.main import app


async def get_response(path: str) -> Response:
    async with AsyncClient(
        transport=ASGITransport(app=app),
        base_url="http://test",
    ) as client:
        return await client.get(path)


def test_health_returns_ready_when_database_probe_succeeds(monkeypatch) -> None:
    class Connection:
        def __enter__(self):
            return self

        def __exit__(self, *_args) -> None:
            return None

        def execute(self, _statement):
            return None

    class Engine:
        def connect(self):
            return Connection()

    monkeypatch.setattr(health_route, "get_engine", lambda: Engine())

    response = asyncio.run(get_response("/health"))

    assert response.status_code == 200
    assert response.json()["status"] == "ok"
    assert response.json()["database"] == "ok"
    assert response.headers["x-request-id"] == response.json()["request_id"]


def test_health_returns_service_unavailable_when_database_probe_fails(monkeypatch) -> None:
    from sqlalchemy.exc import OperationalError

    class Engine:
        def connect(self):
            raise OperationalError("SELECT 1", {}, RuntimeError("unavailable"))

    monkeypatch.setattr(health_route, "get_engine", lambda: Engine())

    response = asyncio.run(get_response("/health"))

    assert response.status_code == 503
    assert response.json()["error"]["code"] == "DATABASE_UNAVAILABLE"
    assert response.json()["error"]["request_id"] == response.headers["x-request-id"]


def test_swagger_openapi_is_available() -> None:
    response = asyncio.run(get_response("/openapi.json"))

    assert response.status_code == 200
    assert "/health" in response.json()["paths"]


def test_http_errors_follow_the_standard_error_envelope() -> None:
    response = asyncio.run(get_response("/unknown-route"))

    assert response.status_code == 404
    assert response.json()["error"]["code"] == "HTTP_ERROR"
    assert response.json()["error"]["request_id"] == response.headers["x-request-id"]
