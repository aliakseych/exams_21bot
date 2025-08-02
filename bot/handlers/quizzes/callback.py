from aiogram.filters.callback_data import CallbackData


class QuizAnswer(CallbackData, prefix="quiz_answer"):
    answer_id: int


class QuizStatus(CallbackData, prefix="quiz_state"):
    stop: bool = False
    start: bool = False
    quiz_id: int | None = None
