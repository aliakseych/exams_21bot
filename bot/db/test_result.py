from datetime import datetime

from bot.db.base import Base

from sqlalchemy import Column, Integer, Sequence, Float, DateTime, ForeignKey
from sqlalchemy.sql.expression import func
from sqlalchemy.orm import Mapped, relationship
from sqlalchemy.ext.asyncio import AsyncSession


class TestResult(Base):
    __tablename__ = "test_result"
    id: Mapped[int] = Column(Integer, Sequence('test_result_id_seq', start=1, increment=1), primary_key=True)
    user_id: Mapped[int] = Column(ForeignKey("user.id"), nullable=False)
    quiz_id: Mapped[int] = Column(ForeignKey("quiz.id"), nullable=False)

    accuracy: Mapped[float] = Column(Float)

    quiz = relationship("Quiz", lazy="joined")
    user = relationship("User", back_populates="taken_tests")

    created_at: Mapped[datetime] = Column(DateTime, default=func.current_timestamp())

async def add_test_result(session: AsyncSession, user_id: int, quiz_id: int, accuracy: int) -> int:
    result = TestResult(
        user_id=user_id,
        quiz_id=quiz_id,
        accuracy=accuracy,
    )

    session.add(result)
    await session.flush()
    await session.refresh(result)
    await session.commit()

    return result.id
