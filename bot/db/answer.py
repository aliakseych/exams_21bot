from bot.db.base import Base

from sqlalchemy import Column, Integer, String, Boolean, ForeignKey, Sequence, select
from sqlalchemy.orm import Mapped
from sqlalchemy.ext.asyncio import AsyncSession

class Answer(Base):
    __tablename__ = "answer"
    id: Mapped[int]  = Column(Integer, Sequence('answer_id_seq', start=1, increment=1), primary_key=True)
    question_id: Mapped[int]  = Column(ForeignKey("question.id"))
    answer: Mapped[str]  = Column(String, nullable=False)

    is_correct = Column(Boolean, nullable=False)

async def add_answer(session: AsyncSession, question_id: str, answer: int, is_correct: bool) -> int:
    answer = Answer(
        question_id=question_id,
        answer=answer,
        is_correct=is_correct
    )

    session.add(answer)
    await session.flush()
    await session.refresh(answer)
    await session.commit()

    return answer.id

async def check_if_correct(session: AsyncSession, answer_id: int) -> int:
    stmt = select(Answer.is_correct).where(Answer.id == answer_id)

    is_correct = (await session.execute(stmt)).scalar()

    return is_correct
