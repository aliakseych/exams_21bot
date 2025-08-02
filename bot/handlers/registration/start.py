from bot.handlers.registration.router import router
from bot.filters.user_exists import UserExists
from bot.handlers.menu.callback import QuizGetter
from bot.db import user

from aiogram.types import Message
from aiogram.filters import Command
from aiogram.utils.keyboard import InlineKeyboardBuilder, InlineKeyboardButton
from sqlalchemy.ext.asyncio import AsyncSession


@router.message(Command(commands=["start"]), UserExists(exists=False))
async def create_user(message: Message, session: AsyncSession) -> None:
    await user.add_user(session, message.from_user.id)

    text = "Welcome to 21Exams bot!\n\nYou have base rating of 1000 and 100% accuracy, which changes when you answer" \
           "the questions (based on hardness level of tests).\n\nUse /start command, or click a button below"

    builder = InlineKeyboardBuilder()
    builder.row(InlineKeyboardButton(text="Get test list", callback_data=QuizGetter(get_all=True).pack()))

    await message.answer(text, reply_markup=builder.as_markup())
