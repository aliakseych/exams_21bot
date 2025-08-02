from aiogram.filters.callback_data import CallbackData


class QuizGetter(CallbackData, prefix="quiz"):
    get_all: bool = False
    quiz_id: int | None = None