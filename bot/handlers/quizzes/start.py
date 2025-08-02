from bot.handlers.quizzes.router import router
from bot.handlers.menu.callback import QuizGetter
from bot.handlers.quizzes.callback import QuizStatus
from bot.db import quiz

from aiogram import F
from aiogram.types import CallbackQuery
from aiogram.filters import StateFilter
from aiogram.utils.keyboard import InlineKeyboardBuilder, InlineKeyboardButton
from sqlalchemy.ext.asyncio import AsyncSession


@router.callback_query(QuizGetter.filter(F.get_all == False and F.quiz_id >= 0), StateFilter(None))
async def quiz_starter(query: CallbackQuery, callback_data: QuizGetter, session: AsyncSession) -> None:
    quiz_ = await quiz.get_quiz(session, callback_data.quiz_id)

    text = f"Information about this quiz:\n\n* Name: {quiz_.name}\n* Rating weight (each question):" \
           f"{quiz_.question_weight}\n* Question count: {quiz_.question_count}\n"

    builder = InlineKeyboardBuilder()
    builder.row(InlineKeyboardButton(text="Start test", callback_data=QuizStatus(start=True, quiz_id=callback_data.quiz_id).pack()))
    builder.row(InlineKeyboardButton(text="Back to all tests", callback_data=QuizGetter(get_all=True, quiz_id=None).pack()))

    await query.message.edit_text(text, reply_markup=builder.as_markup())
