from bot.db.base import Base

from sqlalchemy import Column, Integer, String, ForeignKey, Sequence, select
from sqlalchemy.sql.expression import func
from sqlalchemy.orm import relationship, Mapped
from sqlalchemy.ext.asyncio import AsyncSession

class Question(Base):
    __tablename__ = "question"
    id: Mapped[int] = Column(Integer, Sequence('question_id_seq', start=1, increment=1), primary_key=True)
    quiz_id: Mapped[int]  = Column(ForeignKey("quiz.id"))
    question: Mapped[str]  = Column(String, nullable=False)

    quiz = relationship("Quiz", back_populates="questions")
    answers = relationship("Answer", lazy="selectin")

async def add_question(session: AsyncSession, question_id: str, answer: int, is_correct: bool) -> int:
    question = Question(
        question_id=question_id,
        answer=answer,
        is_correct=is_correct
    )

    session.add(question)
    await session.flush()
    await session.refresh(question)

    return question.id

async def get_random_question(session: AsyncSession, quiz_id: int, used_questions_ids: list[int]) -> Question:
    stmt = select(Question).where(Question.id.notin_(used_questions_ids)).where(Question.quiz_id == quiz_id).order_by(func.random()).limit(1)

    question = (await session.execute(stmt)).scalar()

    return question
