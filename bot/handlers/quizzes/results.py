from bot.handlers.quizzes.router import router
from bot.handlers.quizzes.callback import QuizAnswer, QuizStatus
from bot.handlers.menu.callback import QuizGetter
from bot.handlers.quizzes.states import QuizState
from bot.db import quiz, answer, user, test_result

from aiogram import F
from aiogram.types import CallbackQuery
from aiogram.fsm.context import FSMContext
from aiogram.utils.keyboard import InlineKeyboardBuilder, InlineKeyboardButton
from sqlalchemy.ext.asyncio import AsyncSession


@router.callback_query(QuizState.result, QuizAnswer.filter())
async def quiz_results(query: CallbackQuery, callback_data: QuizAnswer, state: FSMContext,
                       session: AsyncSession) -> None:
    data = await state.get_data()
    quiz_: quiz.Quiz = data.get("quiz")
    question_count: int = data.get("question_count")

    answer_id = callback_data.answer_id
    is_correct = await answer.check_if_correct(session, answer_id)

    right_ans_count = data.get("right_ans_count")
    wrong_ans_count = data.get("wrong_ans_count")
    if is_correct:
        right_ans_count += 1
    else:
        wrong_ans_count += 1

    user_ = await user.get_user(session, query.from_user.id)

    # update rating and accuracy
    added_rating = right_ans_count * quiz_.question_weight
    removed_rating = wrong_ans_count * quiz_.question_weight
    current_rating = user_.rating + added_rating - removed_rating

    accuracy = right_ans_count / question_count
    average_accuracy = (accuracy + user_.accuracy) / 2

    await user.update_user_statistics(session, query.from_user.id, current_rating, average_accuracy)

    text = f"'{quiz_.name}' test results\n\nAnswered right: {right_ans_count} (+{added_rating} rating)\n" \
           f"Answered wrong: {wrong_ans_count} (-{removed_rating} rating)\nAccuracy is {accuracy*100}%\n\nYour new " \
           f"rating: {current_rating}"
    builder = InlineKeyboardBuilder()
    builder.row(
        InlineKeyboardButton(text="Back to tests", callback_data=QuizGetter(get_all=True, quiz_id=None).pack())
    )
    builder.row(InlineKeyboardButton(text="Back to menu", callback_data="menu"))

    await test_result.add_test_result(session, query.from_user.id, quiz_.id, accuracy)

    await state.clear()
    await query.message.edit_text(text, reply_markup=builder.as_markup())


@router.callback_query(QuizState.answer, QuizStatus.filter(F.stop))
async def quit_quiz(query: CallbackQuery, state: FSMContext, session: AsyncSession) -> None:
    data = await state.get_data()
    quiz_: quiz.Quiz = data.get("quiz")
    question_count: int = data.get("question_count")
    right_ans_count = data.get("right_ans_count")
    wrong_ans_count = data.get("wrong_ans_count")

    user_ = await user.get_user(session, query.from_user.id)

    # update rating and accuracy
    added_rating = right_ans_count * quiz_.question_weight
    removed_rating = wrong_ans_count * quiz_.question_weight
    current_rating = user_.rating + added_rating - removed_rating

    accuracy = right_ans_count / question_count
    average_accuracy = (accuracy + user_.accuracy) / 2

    await user.update_user_statistics(session, query.from_user.id, current_rating, average_accuracy)

    text = f"You've quit '{quiz_.name}' test\n\nAnswered {question_count}/{quiz_.question_count} questions\n" \
           f"right: {right_ans_count} (+{added_rating} rating)\nAnswered wrong: {wrong_ans_count} (-{removed_rating}" \
           f"rating)\nAccuracy is {accuracy*100}%\n\nYour new rating: {current_rating}"

    builder = InlineKeyboardBuilder()
    builder.row(
        InlineKeyboardButton(text="Back to tests", callback_data=QuizGetter(get_all=True, quiz_id=None).pack())
    )
    builder.row(InlineKeyboardButton(text="Back to menu", callback_data="menu"))

    await test_result.add_test_result(session, query.from_user.id, quiz_.id, accuracy)

    await state.clear()
    await query.message.edit_text(text, reply_markup=builder.as_markup())