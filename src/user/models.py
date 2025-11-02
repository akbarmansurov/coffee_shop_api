import uuid
from datetime import datetime, timedelta, timezone
from typing import Annotated

from sqlalchemy import Boolean, DateTime, Integer, String
from sqlalchemy.dialects.postgresql import TIMESTAMP
from sqlalchemy.dialects.postgresql import UUID as PG_UUID
from sqlalchemy.orm import Mapped, mapped_column

from src.core.config import settings
from src.core.models import Base, TimestampMixin
from src.user.enums import UserRole

UTCDateTime = Annotated[datetime, DateTime(timezone=True)]


class UserModel(Base, TimestampMixin):
    __tablename__ = "users"

    id: Mapped[uuid.UUID] = mapped_column(
        PG_UUID(as_uuid=True), primary_key=True, default=uuid.uuid4
    )
    first_name: Mapped[str] = mapped_column(String(30), nullable=True)
    last_name: Mapped[str] = mapped_column(String(30), nullable=True)
    email: Mapped[str] = mapped_column(
        String(255), unique=True, nullable=False, index=True
    )
    password_hash: Mapped[str] = mapped_column(nullable=False)
    role: Mapped[UserRole] = mapped_column(default=UserRole.user, nullable=False)
    is_verified: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)


class OTP(Base, TimestampMixin):
    __tablename__ = "otps"

    id: Mapped[uuid.UUID] = mapped_column(
        PG_UUID(as_uuid=True), primary_key=True, default=uuid.uuid4
    )
    code: Mapped[int] = mapped_column(Integer)
    email: Mapped[str] = mapped_column(String(255), nullable=False)
    expires_at: Mapped[UTCDateTime] = mapped_column(
        TIMESTAMP(timezone=True), nullable=False
    )

    @staticmethod
    def get_expiration_time() -> datetime:
        return datetime.now(timezone.utc) + timedelta(
            minutes=settings.OTP_LIFETIME_MINUTES
        )
