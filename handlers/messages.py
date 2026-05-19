import html

from aiogram.filters import Command
from aiogram.types import Message, ReplyKeyboardRemove

from ..config import START_TEST_BUTTON, TOTAL_QUESTIONS
from ..dispatcher import dp
from ..keyboards import keyboard
from ..services.testing import ask_question, process_answer
from ..state import create_test_state, create_user_state, users


@dp.message(Command("start"))
async def start(message: Message):
    users[message.from_user.id] = create_user_state()
    await message.answer(
        "Здравствуйте! Введите id сотрудника.",
        reply_markup=ReplyKeyboardRemove(),
    )


@dp.message()
async def handle_message(message: Message):
    text = (message.text or "").strip()
    user_id = message.from_user.id

    if user_id not in users:
        users[user_id] = create_user_state()

    user = users[user_id]

    if user["state"] == "wait_id":
        user["employee_id"] = text
        user["state"] = "ready"
        await message.answer(
            f"ID сотрудника <b>{html.escape(text)}</b> принят.\nНажмите кнопку, чтобы перейти к тестированию.",
            reply_markup=keyboard([[START_TEST_BUTTON]]),
        )
        return

    if user["state"] == "testing":
        await process_answer(message, text)
        return

    if text == START_TEST_BUTTON:
        test = create_test_state()
        user["state"] = "testing"
        user["test"] = test
        await message.answer(
            f"Начинаем тест. Всего вопросов: <b>{TOTAL_QUESTIONS}</b>."
        )
        await ask_question(message, user_id, test)
        return

    if not user["employee_id"]:
        await message.answer("Сначала отправьте /start и введите id сотрудника.")
        return

    await message.answer(
        "Нажмите кнопку «Перейти к тестированию».",
        reply_markup=keyboard([[START_TEST_BUTTON]]),
    )

