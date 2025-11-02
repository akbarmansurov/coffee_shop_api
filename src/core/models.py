from datetime import datetime
from typing import Annotated

from sqlalchemy import DateTime, func
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column

UTCDateTime = Annotated[datetime, DateTime(timezone=True)]


class Base(DeclarativeBase):
    pass


class TimestampMixin:
    created_at: Mapped[UTCDateTime] = mapped_column(server_default=func.now())
    updated_at: Mapped[UTCDateTime] = mapped_column(
        server_default=func.now(), onupdate=func.now()
    )
