from aiogram.fsm.state import StatesGroup, State


class QuizState(StatesGroup):
    question = State()
    answer = State()
    result = State()
