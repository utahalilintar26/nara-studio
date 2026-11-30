from app.agents.providers.base import LLMProvider
from app.agents.providers.openai import OpenAIAdapter
from app.core.errors import APIException


def create_llm_provider(provider: str, model: str) -> LLMProvider:
    if provider.casefold() == "openai":
        return OpenAIAdapter(model=model)
    raise APIException(
        status_code=422,
        code="LLM_PROVIDER_UNSUPPORTED",
        message=f"Provider '{provider}' is not configured.",
    )
