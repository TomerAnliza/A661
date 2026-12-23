# app/db/session.py
from sqlalchemy.ext.asyncio import async_sessionmaker, create_async_engine

from app.db.base import Base
from app.settings import settings

engine = create_async_engine(settings.database_url)
SessionLocal = async_sessionmaker(engine, expire_on_commit=False)  # *


async def reset_database() -> None:
    # engine.begin() opens a Transaction
    async with engine.begin() as conn:
        # drop_all and create_all are sync functions,
        # run_sync runs them on the async connection.
        await conn.run_sync(Base.metadata.drop_all)  # DROP TABLE for every model
        await conn.run_sync(Base.metadata.create_all)  # CREATE TABLE for every model
