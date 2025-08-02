from bot.db.base import Base

from sqlalchemy import Column, Integer, String, Sequence, select, Row
from sqlalchemy.orm import relationship, Mapped
from sqlalchemy.ext.asyncio import AsyncSession

class Quiz(Base):
    __tablename__ = "quiz"
    id: Mapped[int] = Column(Integer, Sequence('quiz_id_seq', start=1, increment=1), primary_key=True)
    name: Mapped[str] = Column(String, nullable=False) #DevOps Q232
    question_weight: Mapped[int] = Column(Integer, nullable=False) # level, 5

    question_count: Mapped[int] = Column(Integer, nullable=False) #30

    questions = relationship("Question", lazy="selectin")

async def get_quiz(session: AsyncSession, quiz_id: int) -> Quiz:
    stmt = select(Quiz).where(Quiz.id == quiz_id)
    quiz = (await session.execute(stmt)).scalar()

    return quiz

async def get_all(session: AsyncSession) -> Sequence[Row[tuple[Quiz]]]:
    stmt = select(Quiz)
    quizzes = (await session.scalars(stmt)).all()

    return quizzes

async def add_quiz(session: AsyncSession, name: str, question_weight: int, is_random: bool, question_count: int) -> int:
    quiz = Quiz(
        name=name,
        question_weight=question_weight,
        is_random=is_random,
        question_count=question_count,
    )

    session.add(quiz)
    await session.flush()
    await session.refresh(quiz)
    await session.commit()

    return quiz.id
