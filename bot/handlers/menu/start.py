from bot.filters.user_exists import UserExists
from bot.handlers.menu.callback import QuizGetter
from bot.handlers.registration.router import router
from bot.db import user, test_result

from aiogram import F
from aiogram.types import Message, CallbackQuery
from aiogram.filters import Command, StateFilter
from aiogram.utils.keyboard import InlineKeyboardBuilder, InlineKeyboardButton
from sqlalchemy.ext.asyncio import AsyncSession

@router.message(Command(commands=["start"]), UserExists(exists=True), StateFilter(None))
@router.callback_query(F.data == "menu", UserExists(exists=True), StateFilter(None))
async def menu(update: CallbackQuery | Message, session: AsyncSession) -> None:
    user_ = await user.get_user_stats(session, update.from_user.id)
    user_tests: list[test_result.TestResult] = user_.taken_tests

    text = f"Hello again!\n\nYour current rating is {user_.rating} (with {round(user_.accuracy*100, 1)}% accuracy)" \
           "\n\nYour latest tests results:"

    for test in user_tests[:5]:
        text += f"\n* {test.quiz.name}, accuracy {test.accuracy}"
    if len(user_tests) == 0:
        text += "\n * You've taken none tests"

    builder = InlineKeyboardBuilder()
    builder.row(InlineKeyboardButton(text="Get all tests", callback_data=QuizGetter(get_all=True).pack()))

    if isinstance(update, Message):
        await update.answer(text, reply_markup=builder.as_markup())
    else:
        await update.message.edit_text(text, reply_markup=builder.as_markup())
