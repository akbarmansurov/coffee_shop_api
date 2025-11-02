from sqlalchemy.ext.asyncio import AsyncSession

from src.auth.models import RefreshTokenModel
from src.core.repository import BaseRepository


class AuthRepository(BaseRepository):
    def __init__(self, session: AsyncSession):
        super().__init__(session, RefreshTokenModel)
