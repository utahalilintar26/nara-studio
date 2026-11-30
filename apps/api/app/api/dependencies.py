import hmac
from collections.abc import Callable, Generator
from typing import Annotated

from fastapi import Header
from pydantic import SecretStr
from sqlalchemy.orm import Session

from app.agents.providers.base import LLMProvider
from app.agents.providers.factory import create_llm_provider
from app.core.config import get_settings
from app.core.errors import APIException
from app.db.session import get_session_factory

ProviderFactory = Callable[[str, str], LLMProvider]


def get_db_session() -> Generator[Session]:
    session = get_session_factory()()
    try:
        yield session
    finally:
        session.close()


def get_provider_factory() -> ProviderFactory:
    return create_llm_provider


def require_internal_key(
    x_internal_key: Annotated[str | None, Header(alias="X-Internal-Key")] = None,
) -> None:
    settings = get_settings()
    configured_key: SecretStr | None = settings.internal_api_key
    expected = configured_key.get_secret_value() if configured_key is not None else ""

    if (
        not expected.strip()
        or not x_internal_key
        or not hmac.compare_digest(x_internal_key.encode(), expected.encode())
    ):
        raise APIException(
            status_code=401,
            code="INTERNAL_AUTH_FAILED",
            message="A valid internal API key is required.",
        )
