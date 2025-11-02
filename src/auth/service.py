import uuid
from datetime import datetime, timezone

from sqlalchemy.ext.asyncio import AsyncSession

from src.auth.models import RefreshTokenModel
from src.auth.repository import AuthRepository
from src.auth.schemas import (JWTTokensDTO, LoginUserModel,
                              RefreshTokenPayload, TokenOutModel)
from src.auth.security import (create_access_token, create_refresh_tolken,
                               decode_access_token, decode_refresh_token)
from src.core.errors import (InvalidCredentialsError, InvalidTokenError,
                             NotVerifiedError, RevokedTokenError,
                             TokenExpiredError)
from src.core.security import verify_password
from src.user.schemas import UserDataDTO
from src.user.service import UserService


class AuthService:
    def __init__(self, session: AsyncSession, user_service: UserService):
        self.repo = AuthRepository(session)
        self.user_service = user_service

    async def _commit(self) -> None:
        try:
            await self.repo.session.commit()
        except Exception:
            await self.repo.session.rollback()
            raise

    async def _generate_jwt_tokens(self, data: dict) -> JWTTokensDTO:
        access_token = create_access_token(data.copy())
        refresh_token = create_refresh_tolken(data.copy())

        return JWTTokensDTO(access_token=access_token, refresh_token=refresh_token)

    async def issue_tokens(self, user_id: uuid.UUID) -> TokenOutModel:
        payload = {"sub": str(user_id)}
        credentials = await self._generate_jwt_tokens(payload)
        obj = RefreshTokenModel(
            jti=credentials.refresh_token.jti,
            user_id=user_id,
            expires_at=credentials.refresh_token.expires_at,
            revoked=False,
        )

        await self.repo.add(obj)

        await self._commit()
        return TokenOutModel(
            access_token=credentials.access_token.token,
            refresh_token=credentials.refresh_token.token,
        )

    async def rotate_refresh_token(self, old_refresh_token: str) -> TokenOutModel:
        payload = decode_refresh_token(old_refresh_token)

        db_token = await self.repo.get(payload.jti)
        if not db_token or db_token.revoked:
            raise RevokedTokenError("Refresh token has been revoked")

        if db_token.expires_at < datetime.now(timezone.utc):
            raise TokenExpiredError("Refresh token has benn expired")

        db_token.revoked = True
        await self._commit()

        return await self.issue_tokens(uuid.UUID(payload.user_id))

    async def authenticate_user(self, email: str, password: str) -> TokenOutModel:
        user = await self.user_service.get_user_by_email(email)
        if not user.is_verified:
            raise NotVerifiedError("Email not verified")
        if not await verify_password(password, user.password_hash):
            raise InvalidCredentialsError("Incorrect email or password")
        return await self.issue_tokens(user.id)

    async def verify_and_issue_tokens(self, email: str, code: int) -> TokenOutModel:
        user = await self.user_service.verify_user(email, code)

        return await self.issue_tokens(user.id)
