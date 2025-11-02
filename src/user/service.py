import random
from secrets import randbelow
from typing import Any
from uuid import UUID

from sqlalchemy.ext.asyncio import AsyncSession

from loggers import get_logger
from src.auth.schemas import LoginUserModel
from src.core.errors import (BadRequestError, ConflictError, InvalidOTPError,
                             NotFoundError)
from src.core.pagination import PaginatedResponse
from src.core.security import get_password_hash
from src.user.models import UserModel
from src.user.repositories.user_repository import UserRepository
from src.user.repositories.verification_repository import OTPRepository
from src.user.schemas import (UserCreateModel, UserDataDTO,
                              UserProfileOutModel, UserProfileUpdateModel)
from src.user.tasks import send_verification_mail_task

logger = get_logger(__name__)


class UserService:
    def __init__(self, session: AsyncSession) -> None:
        self.user_repo = UserRepository(session)
        self.otp_repo = OTPRepository(session)

    async def _commit(self) -> None:
        try:
            await self.user_repo.session.commit()
        except Exception:
            await self.user_repo.session.rollback()
            raise

    async def create_user(self, data: UserCreateModel) -> UserProfileOutModel:
        email_norm = data.email.strip().lower()
        existing = await self.user_repo.get_by_email(email_norm)
        if existing:
            raise ConflictError("User with this email already exists.")
        user = UserModel(
            email=email_norm,
            password_hash=await get_password_hash(data.password),
            first_name=data.first_name,
            last_name=data.last_name,
        )

        obj = await self.user_repo.add(user)
        await self._commit()

        await self.send_verification_message(email_norm)

        return UserProfileOutModel.model_validate(obj)

    async def update_user(
        self, id: UUID, payload: dict[str, Any]
    ) -> UserProfileOutModel:
        if not payload:
            raise BadRequestError("No fields provided for update")

        obj = await self.user_repo.update(id, payload)
        if not obj:
            raise NotFoundError("User not found.")

        await self._commit()
        await self.user_repo.session.refresh(obj)
        return UserProfileOutModel.model_validate(obj)

    async def delete_user(self, id: UUID) -> None:
        deleted = await self.user_repo.delete(id)
        if not deleted:
            raise NotFoundError("User not found.")
        await self._commit()
        return None

    async def get_user_by_id(self, id: UUID) -> UserProfileOutModel:
        user = await self.user_repo.get(id)
        if not user:
            raise NotFoundError("User not found.")
        return UserProfileOutModel.model_validate(user)

    async def get_user_by_email(self, email: str) -> UserDataDTO:
        user = await self.user_repo.get_by_email(email)
        if not user:
            raise NotFoundError("User not found")
        return UserDataDTO.model_validate(user)

    async def send_verification_message(self, email: str) -> None:
        code = randbelow(900000) + 100000
        otp = await self.otp_repo.create(email=email, code=code)
        await self._commit()

        logger.info(f"Verification code for {email}: {otp.code}")

        send_verification_mail_task.delay(email, otp.code)

    async def verify_user(self, email: str, code: int) -> UserProfileOutModel:
        user = await self.user_repo.get_by_email(email)
        if not user:
            raise NotFoundError("User with this email not found")

        is_valid = await self.otp_repo.verify(code=code, email=email)
        if not is_valid:
            raise InvalidOTPError("Invalid or expired verification code")

        await self.user_repo.update(user.id, {"is_verified": True})

        await self.otp_repo.delete_by_email(email)

        await self._commit()
        return UserProfileOutModel.model_validate(user)

    async def list_users(
        self, limit: int, offset: int, search: str | None = None
    ) -> PaginatedResponse[UserProfileOutModel]:
        user_list, total = await self.user_repo.list_users_with_total(
            limit, offset, search
        )
        return PaginatedResponse[UserProfileOutModel](
            total=total,
            limit=limit,
            offset=offset,
            items=[UserProfileOutModel.model_validate(user) for user in user_list],
        )
