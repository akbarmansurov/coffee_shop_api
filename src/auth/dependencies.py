from uuid import UUID

from fastapi import Depends, Security
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from sqlalchemy.ext.asyncio import AsyncSession

from src.auth.security import decode_access_token
from src.auth.service import AuthService
from src.core.database import get_session
from src.core.errors import (InvalidTokenError, NotVerifiedError,
                             PermissionDeniedError)
from src.user.dependencies import get_user_service
from src.user.enums import UserRole
from src.user.schemas import UserProfileOutModel
from src.user.service import UserService

token_bearer = HTTPBearer(auto_error=False)


class UserAuthDependency:
    def __init__(self, role: UserRole | None = None) -> None:
        self.role = role

    async def __call__(
        self,
        cred: HTTPAuthorizationCredentials = Security(token_bearer),
        user_service: UserService = Depends(get_user_service),
    ) -> UserProfileOutModel:
        if cred is None:
            raise InvalidTokenError("Not authenticated")

        token = cred.credentials
        payload = decode_access_token(token)

        user = await user_service.get_user_by_id(UUID(payload.user_id))

        if not user.is_verified:
            raise NotVerifiedError("User not verified.")

        if self.role is not None and user.role != self.role:
            raise PermissionDeniedError("Insufficient role privileges")

        return user


def get_auth_service(
    session: AsyncSession = Depends(get_session),
    user_service: UserService = Depends(get_user_service),
) -> AuthService:
    return AuthService(session, user_service)
