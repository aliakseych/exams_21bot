from bot.handlers.quizzes.router import router
from bot.handlers.quizzes.callback import QuizStatus, QuizAnswer
from bot.handlers.quizzes.states import QuizState
from bot.db import quiz, question, answer

from aiogram import F
from aiogram.types import CallbackQuery
from aiogram.fsm.context import FSMContext
from aiogram.filters import StateFilter
from aiogram.utils.keyboard import InlineKeyboardBuilder, InlineKeyboardButton
from sqlalchemy.ext.asyncio import AsyncSession


@router.callback_query(StateFilter(None), QuizStatus.filter(F.start == True))
async def first_question_getter(query: CallbackQuery, callback_data: QuizStatus, state: FSMContext,
                                session: AsyncSession) -> None:
    quiz_ = await quiz.get_quiz(session, callback_data.quiz_id)
    await state.set_state(QuizState.answer)

    question_ = await question.get_random_question(session, quiz_.id, [])

    text = f"Good luck!\n\nQuestion №1:\n{question_.question}"
    builder = InlineKeyboardBuilder()
    for answer_ in question_.answers:
        builder.row(
            InlineKeyboardButton(
                text=answer_.answer, callback_data=QuizAnswer(answer_id=answer_.id).pack()
            )
        )
    builder.row(InlineKeyboardButton(text="- - - - -", callback_data="none"))
    builder.row(InlineKeyboardButton(text="Quit from quiz", callback_data=QuizStatus(stop=True).pack()))

    # update used questions list
    await state.update_data(
        last_selected_quiz=quiz_,
        used_questions=[question_.id],
        question_count=1,
        right_ans_count=0,
        wrong_ans_count=0,
        quiz=quiz_,
    )

    await query.message.edit_text(text, reply_markup=builder.as_markup())

@router.callback_query(QuizState.answer, QuizAnswer.filter())
async def question_getter(query: CallbackQuery, callback_data: QuizAnswer, state: FSMContext,
                          session: AsyncSession) -> None:
    data = await state.get_data()
    quiz_: quiz.Quiz = data.get("quiz")

    answer_id = callback_data.answer_id
    is_correct = await answer.check_if_correct(session, answer_id)

    right_ans_count = data.get("right_ans_count")
    wrong_ans_count = data.get("wrong_ans_count")
    if is_correct:
        right_ans_count += 1
    else:
        wrong_ans_count += 1

    # if this is last question - continue to result afterward
    question_count: int = data.get("question_count")
    if question_count+1 >= quiz_.question_count:
        await state.set_state(QuizState.result)

    # get random question, which has not been used
    used_question_list: list[int] = data.get("used_questions")
    question_ = await question.get_random_question(session, quiz_.id, used_question_list)
    text = f"Question №{question_count}:\n\n{question_.question}"
    builder = InlineKeyboardBuilder()
    for answer_ in question_.answers:
        builder.row(
            InlineKeyboardButton(
                text=answer_.answer, callback_data=QuizAnswer(answer_id=answer_.id).pack()
            )
        )
    builder.row(InlineKeyboardButton(text="- - - - -", callback_data="none"))
    builder.row(InlineKeyboardButton(text="Quit from quiz", callback_data=QuizStatus(stop=True).pack()))

    # update used questions list
    used_question_list.append(question_.id)
    await state.update_data(
        used_questions=used_question_list,
        right_ans_count=right_ans_count,
        wrong_ans_count=wrong_ans_count,
        question_count=question_count+1,
    )

    await query.message.edit_text(text, reply_markup=builder.as_markup())
