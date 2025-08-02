from datetime import datetime

from bot.db.base import Base

from sqlalchemy import Column, BigInteger, Integer, select, update, Sequence, Float, DateTime
from sqlalchemy.sql.expression import func
from sqlalchemy.orm import Mapped, relationship, selectinload
from sqlalchemy.ext.asyncio import AsyncSession

class User(Base):
    __tablename__ = "user"
    id: Mapped[int] = Column(Integer, Sequence('users_id_seq', start=1, increment=1), primary_key=True)
    telegram_id: Mapped[int] = Column(BigInteger, nullable=False)

    rating: Mapped[int] = Column(Integer, default=1000)
    accuracy: Mapped[float] = Column(Float, default=1)

    taken_tests = relationship("TestResult")

    created_at: Mapped[datetime] = Column(DateTime, default=func.current_timestamp())

async def get_user(session: AsyncSession, telegram_id: int) -> User:
    stmt = select(User).where(User.telegram_id == telegram_id)

    user = (await session.execute(stmt)).scalar()
    return user

async def get_user_stats(session: AsyncSession, telegram_id: int) -> User:
    stmt = select(User).where(User.telegram_id == telegram_id).options(selectinload(User.taken_tests))

    user = (await session.execute(stmt)).scalar()
    return user

async def update_user_statistics(session: AsyncSession, telegram_id: int, new_rating: int, new_accuracy: float) -> None:
    stmt = update(User).where(User.telegram_id == telegram_id).values(rating=new_rating, accuracy=new_accuracy)

    await session.execute(stmt)
    await session.commit()

async def add_user(session: AsyncSession, telegram_id: int) -> int:
    user = User(telegram_id=telegram_id)

    session.add(user)
    await session.flush()
    await session.refresh(user)
    await session.commit()

    return user.id
