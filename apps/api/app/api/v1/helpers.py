from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.core.errors import APIException


def commit_or_raise_conflict(session: Session) -> None:
    try:
        session.commit()
    except IntegrityError as exc:
        session.rollback()
        raise APIException(
            status_code=409,
            code="DATABASE_CONFLICT",
            message="The request conflicts with existing data or a database constraint.",
        ) from exc
