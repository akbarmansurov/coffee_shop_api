from sqlalchemy import delete, exists, func, select, text
from sqlalchemy.ext.asyncio import AsyncSession

from src.core.repository import BaseRepository
from src.user.models import OTP


class OTPRepository(BaseRepository[OTP]):
    def __init__(self, session: AsyncSession):
        self.session = session

    async def create(self, email: str, code: int) -> OTP:
        await self.session.execute(delete(OTP).where(OTP.email == email))
        otp = OTP(email=email, code=code, expires_at=OTP.get_expiration_time())
        self.session.add(otp)
        await self.session.flush()
        await self.session.refresh(otp)
        return otp

    async def verify(self, code: int, email: str) -> bool:
        stmt = select(
            exists().where(
                OTP.code == code, OTP.email == email, OTP.expires_at > func.now()
            )
        )
        result = await self.session.execute(stmt)
        return bool(result.scalar())

    async def delete_by_email(self, email: str) -> None:
        await self.session.execute(delete(OTP).where(OTP.email == email))
