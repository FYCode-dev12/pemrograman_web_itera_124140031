from datetime import datetime, timezone
from sqlalchemy import Column, DateTime, Integer
from .meta import Base


def utc_now():
    """Mengembalikan timestamp UTC saat ini yang sadar timezone."""
    return datetime.now(timezone.utc)


class BaseModel(Base):
    """Model dasar abstrak berisi id auto-increment dan timestamp audit."""

    __abstract__ = True

    id = Column(Integer, primary_key=True, autoincrement=True)
    created_at = Column(DateTime(timezone=True), default=utc_now, nullable=False)
    updated_at = Column(
        DateTime(timezone=True),
        default=utc_now,
        onupdate=utc_now,
        nullable=False,
    )
