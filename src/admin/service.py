from typing import Any
from uuid import UUID

from src.core.pagination import PaginatedResponse
from src.user.schemas import UserProfileOutModel
from src.user.service import UserService


class AdminService:
    def __init__(self, user_service: UserService):
        self.user_service = user_service

    async def get_user_by_id(self, user_id: UUID) -> UserProfileOutModel:
        return await self.user_service.get_user_by_id(user_id)

    async def delete_user(self, user_id: UUID) -> None:
        return await self.user_service.delete_user(user_id)

    async def list_users(
        self, limit: int = 20, offset: int = 0, search: str | None = None
    ) -> PaginatedResponse[UserProfileOutModel]:
        return await self.user_service.list_users(limit, offset, search)

    async def update_user(
        self, user_id: UUID, payload: dict[str, Any]
    ) -> UserProfileOutModel:
        return await self.user_service.update_user(user_id, payload)
