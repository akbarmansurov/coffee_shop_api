from typing import AsyncGenerator

from sqlalchemy import create_engine, func, select
from sqlalchemy.ext.asyncio import (AsyncSession, async_sessionmaker,
                                    create_async_engine)
from sqlalchemy.orm import sessionmaker

from src.core.config import settings

async_engine = create_async_engine(url=settings.DATABASE_URL_ASYNC)

sync_engine = create_engine(url=settings.DATABASE_URL_SYNC)

sync_session = sessionmaker(bind=sync_engine)


async_session = async_sessionmaker(bind=async_engine, expire_on_commit=False)


async def get_session() -> AsyncGenerator[AsyncSession, None]:
    async with async_session() as session:
        yield session
