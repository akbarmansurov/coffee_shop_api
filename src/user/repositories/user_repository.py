from sqlalchemy import func, or_, select
from sqlalchemy.ext.asyncio import AsyncSession

from src.core.repository import BaseRepository
from src.user.models import UserModel


class UserRepository(BaseRepository[UserModel]):
    def __init__(self, session: AsyncSession) -> None:
        super().__init__(session, UserModel)

    async def get_by_email(self, email: str) -> UserModel | None:
        stmt = select(self.model).where(self.model.email == email)
        result = await self.session.execute(stmt)
        return result.scalar_one_or_none()

    async def list_users_with_total(
        self, limit: int, offset: int, search: str | None = None
    ) -> tuple[list[UserModel], int]:
        base_query = select(self.model)
        filters = None

        if search:
            filters = or_(
                self.model.email.ilike(f"%{search}%"),
                self.model.first_name.ilike(f"%{search}%"),
                self.model.last_name.ilike(f"%{search}%"),
            )
            base_query = base_query.where(filters)

        count_stmt = select(func.count()).select_from(self.model)
        if filters is not None:
            count_stmt = count_stmt.where(filters)

        stmt = base_query.limit(limit).offset(offset)

        result = await self.session.execute(stmt)
        users = list(result.scalars().all())

        total_result = await self.session.execute(count_stmt)
        total = total_result.scalar_one()
        return users, total
