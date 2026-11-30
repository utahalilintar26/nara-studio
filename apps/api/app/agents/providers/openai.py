import asyncio
import json
import logging
from collections.abc import Iterable
from typing import Protocol

from openai import (
    APIConnectionError,
    APIStatusError,
    APITimeoutError,
    AsyncOpenAI,
    RateLimitError,
)
from openai.types.chat import ChatCompletionMessageParam, ParsedChatCompletion
from pydantic import BaseModel

from app.agents.models import AgentResponse, AgentTaskInput, TokenUsage
from app.agents.providers.base import LLMProvider
from app.core.config import get_settings

logger = logging.getLogger(__name__)


class _ChatCompletionsClient(Protocol):
    async def parse(
        self,
        *,
        messages: Iterable[ChatCompletionMessageParam],
        model: str,
        response_format: type[BaseModel],
    ) -> ParsedChatCompletion[BaseModel]: ...


class _ChatClient(Protocol):
    completions: _ChatCompletionsClient


class _OpenAIClient(Protocol):
    chat: _ChatClient

    async def close(self) -> None: ...


class LLMProviderError(RuntimeError):
    pass


class ProviderConfigurationError(LLMProviderError):
    pass


class StructuredOutputError(LLMProviderError):
    pass


class OpenAIAdapter(LLMProvider):
    def __init__(
        self,
        model: str,
        *,
        timeout_seconds: float = 30.0,
        max_retries: int = 3,
        retry_base_delay_seconds: float = 0.5,
        client: _OpenAIClient | None = None,
    ) -> None:
        if not model.strip():
            raise ValueError("OpenAI model must not be empty.")
        if timeout_seconds <= 0:
            raise ValueError("timeout_seconds must be greater than zero.")
        if not 0 <= max_retries <= 3:
            raise ValueError("max_retries must be between zero and three.")
        if retry_base_delay_seconds < 0:
            raise ValueError("retry_base_delay_seconds must not be negative.")

        self._model = model.strip()
        self._timeout_seconds = timeout_seconds
        self._max_retries = max_retries
        self._retry_base_delay_seconds = retry_base_delay_seconds
        self._client = client
        self._owns_client = client is None

    async def generate(
        self,
        *,
        system_prompt: str,
        task: AgentTaskInput,
        response_schema: type[BaseModel],
    ) -> AgentResponse:
        if not system_prompt.strip():
            raise ValueError("system_prompt must not be empty.")

        user_content = json.dumps(
            {"input": task.input_data, "context": task.context},
            ensure_ascii=False,
            separators=(",", ":"),
        )
        completion = await self._create_completion(
            system_prompt=system_prompt,
            user_content=user_content,
            response_schema=response_schema,
        )

        if not completion.choices:
            raise StructuredOutputError("OpenAI returned no completion choices.")

        message = completion.choices[0].message
        if message.refusal:
            raise StructuredOutputError("OpenAI refused to generate the requested output.")
        if message.parsed is None:
            raise StructuredOutputError("OpenAI response did not contain parsed structured output.")

        parsed_output = response_schema.model_validate(message.parsed)
        usage = completion.usage
        token_usage = TokenUsage(
            input_tokens=usage.prompt_tokens if usage is not None else None,
            output_tokens=usage.completion_tokens if usage is not None else None,
            total_tokens=usage.total_tokens if usage is not None else None,
        )
        logger.info(
            "LLM request completed",
            extra={
                "provider": "openai",
                "model": completion.model,
                "input_tokens": token_usage.input_tokens,
                "output_tokens": token_usage.output_tokens,
                "total_tokens": token_usage.total_tokens,
            },
        )
        return AgentResponse(
            output=parsed_output.model_dump(mode="json"),
            provider="openai",
            model=completion.model,
            usage=token_usage,
        )

    async def aclose(self) -> None:
        if self._client is not None and self._owns_client:
            await self._client.close()
            self._client = None

    async def _create_completion(
        self,
        *,
        system_prompt: str,
        user_content: str,
        response_schema: type[BaseModel],
    ) -> ParsedChatCompletion[BaseModel]:
        client = self._get_client()
        messages: list[ChatCompletionMessageParam] = [
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": user_content},
        ]

        for attempt in range(self._max_retries + 1):
            try:
                return await client.chat.completions.parse(
                    model=self._model,
                    messages=messages,
                    response_format=response_schema,
                )
            except (APIConnectionError, APITimeoutError, RateLimitError, APIStatusError) as error:
                retryable = not isinstance(error, APIStatusError) or (
                    error.status_code in {408, 409, 429} or error.status_code >= 500
                )
                if not retryable:
                    raise LLMProviderError(
                        f"OpenAI returned non-retryable status {error.status_code}."
                    ) from error
                if attempt >= self._max_retries:
                    raise LLMProviderError(
                        f"OpenAI request failed after {attempt + 1} attempts."
                    ) from error

                logger.warning(
                    "Transient OpenAI request failure; retrying",
                    extra={
                        "provider": "openai",
                        "model": self._model,
                        "attempt": attempt + 1,
                        "max_retries": self._max_retries,
                    },
                )
                await asyncio.sleep(self._retry_base_delay_seconds * (2**attempt))

        raise LLMProviderError("OpenAI request ended without a response.")

    def _get_client(self) -> _OpenAIClient:
        if self._client is None:
            api_key_setting = get_settings().openai_api_key
            api_key = api_key_setting.get_secret_value().strip() if api_key_setting else ""
            if not api_key:
                raise ProviderConfigurationError("OPENAI_API_KEY must be configured.")
            self._client = AsyncOpenAI(
                api_key=api_key,
                timeout=self._timeout_seconds,
                max_retries=0,
            )
        return self._client
