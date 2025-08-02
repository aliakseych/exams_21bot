from bot.filters.user_exists import UserExists
from bot.handlers.menu.callback import QuizGetter
from bot.handlers.registration.router import router
from bot.db import quiz, user

from aiogram import F
from aiogram.types import CallbackQuery
from aiogram.filters import StateFilter
from aiogram.utils.keyboard import InlineKeyboardBuilder, InlineKeyboardButton
from aiogram.fsm.context import FSMContext
from sqlalchemy.ext.asyncio import AsyncSession

@router.callback_query(QuizGetter.filter(F.get_all == True), UserExists(exists=True), StateFilter(None))
async def get_all_quizzes(query: CallbackQuery, session: AsyncSession, state: FSMContext) -> None:
    await state.clear()

    quizzes: list[quiz.Quiz] = await quiz.get_all(session)
    user_ = await user.get_user(session, query.from_user.id)

    text = f"Your current rating is {user_.rating}\n\nHere is the list of all tests"
    builder = InlineKeyboardBuilder()
    for quiz_ in quizzes:
        builder.row(InlineKeyboardButton(text=quiz_.name, callback_data=QuizGetter(quiz_id=quiz_.id, get_all=False).pack()))
    builder.row(InlineKeyboardButton(text="Back to menu", callback_data="menu"))

    await query.message.edit_text(text, reply_markup=builder.as_markup())
