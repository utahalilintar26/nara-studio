from typing import Any

from pydantic import BaseModel


class APIError(BaseModel):
    code: str
    message: str
    details: Any = None
    request_id: str


class APIErrorResponse(BaseModel):
    error: APIError
