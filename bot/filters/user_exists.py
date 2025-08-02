from sqlalchemy.ext.asyncio import AsyncSession

from bot.db import user

from aiogram import Router
from aiogram.filters import Filter
from aiogram.types import TelegramObject

router = Router()


class UserExists(Filter):
    def __init__(self, exists: bool) -> None:
        self.exists = exists

    async def __call__(self, event: TelegramObject, session: AsyncSession) -> bool:
        user_id = event.from_user.id

        user_ = await user.get_user(session, user_id)

        user_exists = False
        if user_ is not None:
            user_exists = True

        return user_exists is self.exists
