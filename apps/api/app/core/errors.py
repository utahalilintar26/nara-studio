from typing import Any

from fastapi.encoders import jsonable_encoder

from app.schemas.common import APIError, APIErrorResponse


class APIException(Exception):
    def __init__(
        self,
        status_code: int,
        code: str,
        message: str,
        details: Any = None,
    ) -> None:
        super().__init__(message)
        self.status_code = status_code
        self.code = code
        self.message = message
        self.details = details


def error_payload(
    *,
    code: str,
    message: str,
    details: Any,
    request_id: str,
) -> dict[str, Any]:
    return APIErrorResponse(
        error=APIError(
            code=code,
            message=message,
            details=jsonable_encoder(details),
            request_id=request_id,
        )
    ).model_dump(mode="json")
