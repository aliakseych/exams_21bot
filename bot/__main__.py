import asyncio
import os

from aiogram import Dispatcher, Bot
from sqlalchemy.ext.asyncio import create_async_engine, async_sessionmaker

from bot.db import Base
from bot.middleware import database
from bot.handlers import register_routers

async def start(botapi_token: str, database_url: str):
    engine = create_async_engine(url=database_url, echo=True)
    sessionmaker = async_sessionmaker(engine, expire_on_commit=False)

    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all, checkfirst=True)

    dispatcher = Dispatcher()
    bot = Bot(token=botapi_token)

    dispatcher.update.middleware(database.DbSessionMiddleware(session_pool=sessionmaker))
    register_routers(dispatcher)

    try:
        print("Started polling")
        await dispatcher.start_polling(bot)
    finally:
        await bot.session.close()
        print("Stopped polling")

if __name__ == '__main__':
    botapi_token_ = os.environ.get("TG_BOTAPI_TOKEN")
    database_url_ = os.environ.get("DB_URL")

    asyncio.run(start(botapi_token_, database_url_))
