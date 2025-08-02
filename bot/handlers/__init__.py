from aiogram import Dispatcher

from bot.handlers import registration, menu, quizzes

def register_routers(dispatcher: Dispatcher):
    dispatcher.include_router(registration.router)
    dispatcher.include_router(menu.router)
    dispatcher.include_router(quizzes.router)
