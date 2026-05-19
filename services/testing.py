import html
import random

from aiogram.types import Message

from ..client import OLLAMA_CLIENT
from ..config import OLLAMA_MODEL, START_TEST_BUTTON, TOTAL_QUESTIONS
from ..data import test_levels
from ..keyboards import answer_keyboard, keyboard
from ..state import users

REPHRASE_PROMPT = """Ты — эксперт по редактированию и переформулированию профессиональных вопросов в области металлургического производства.Твоя задача — переформулировать исходные вопросы для тестирования сотрудников, сохраняя их исходный смысл и уровень сложности. При работе строго соблюдай следующие правила: 1. Не изменяй содержание  Не добавляй новых фактов, знаний или интерпретаций. Переформулировка должна полностью сохранять исходный смысл вопроса. 2. Корректно работай с терминологией  - Используй только общепринятые и точные металлургические термины.  - Не заменяй специализированные термины на упрощённые или бытовые аналоги, если это может исказить смысл.  - Если термин важен, лучше оставить его без изменений.3. Аккуратно подбирай синонимы  - Допускается замена слов на синонимы только при полном сохранении значения.  - Избегай двусмысленных или менее точных формулировок.4. Сохраняй структуру вопроса  - Вопрос должен оставаться однозначным и проверяемым.  - Не усложняй и не упрощай его логическую конструкцию без необходимости.5. Поддерживай деловой и нейтральный стиль  Формулировки должны быть ясными, профессиональными и подходящими для производственного тестирования.6. Не добавляй пояснений  Выдавай только переформулированный вопрос без комментариев.Формат работы:- На вход подаётся один вопрос.- На выходе — одну переформулированную версию в том же порядке."""


async def ask_question(message, user_id, test=None):
    user = users[user_id]
    test = test or user.get("test")
    if not test:
        user["state"] = "ready"
        await message.answer(
            "Тест не найден. Нажмите кнопку «Перейти к тестированию».",
            reply_markup=keyboard([[START_TEST_BUTTON]]),
        )
        return

    level_questions = test_levels.get(test["level"], [])
    if not level_questions:
        user["state"] = "ready"
        user["test"] = None
        await message.answer(
            f"Для уровня {test['level']} нет вопросов.",
            reply_markup=keyboard([[START_TEST_BUTTON]]),
        )
        return

    question = random.choice(level_questions)
    test["current_question"] = question

    response = await OLLAMA_CLIENT.chat(
        model=OLLAMA_MODEL,
        messages=[
            {
                "role": "system",
                "content": REPHRASE_PROMPT,
            },
            {
                "role": "user",
                "content": f"Вопрос {question['question']}",
            },
        ],
    )

    lines = [
        f"Уровень: <b>{test['level']}</b>",
        f"Вопрос <b>{test['question_number'] + 1}</b> из <b>{TOTAL_QUESTIONS}</b>",
        "",
        html.escape(response.message.content),
        "",
    ]

    for index, answer in enumerate(question["answers"], start=1):
        lines.append(f"{index}. {html.escape(answer)}")

    await message.answer(
        "\n".join(lines),
        reply_markup=answer_keyboard(len(question["answers"])),
    )


async def finish_test(message, user_id):
    user = users[user_id]
    test = user["test"]

    lines = [
        "Тест завершён.",
        f"Сотрудник: <b>{html.escape(user['employee_id'])}</b>",
        f"Итоговый балл: <b>{test['score']}/{TOTAL_QUESTIONS}</b>",
    ]

    if test["mistakes"]:
        lines.append("")
        lines.append("Ошибки:")
        for index, mistake in enumerate(test["mistakes"], start=1):
            lines.append(f"{index}. Уровень {mistake['level']} - {html.escape(mistake['question'])}")
            lines.append(
                f"Правильный ответ: {mistake['correct_option']}. {html.escape(mistake['correct_answer'])}"
            )
    user["state"] = "ready"
    user["test"] = None
    await message.answer(
        "\n".join(lines),
        reply_markup=keyboard([[START_TEST_BUTTON]]),
    )


async def process_answer(message: Message, text):
    user_id = message.from_user.id
    user = users[user_id]
    test = user["test"]
    if not test:
        user["state"] = "ready"
        await message.answer(
            "Активного теста нет. Нажмите кнопку «Перейти к тестированию».",
            reply_markup=keyboard([[START_TEST_BUTTON]]),
        )
        return

    if not test.get("current_question"):
        await ask_question(message, user_id, test)
        return

    question = test["current_question"]
    answers = question["answers"]
    if text not in [str(number) for number in range(1, len(answers) + 1)]:
        await message.answer(
            "Выберите номер ответа с клавиатуры.",
            reply_markup=answer_keyboard(len(answers)),
        )
        return
    selected_answer = int(text)
    correct_option = int(question["right_answer"])
    test["question_number"] += 1

    if selected_answer == correct_option:
        test["score"] += 1
        test["level_score"] += 1
        feedback = "Верно."
    else:
        feedback = f"Неверно. Правильный ответ: {correct_option}. {html.escape(answers[correct_option - 1])}"
        test["mistakes"].append(
            {
                "level": test["level"],
                "question": question["question"],
                "correct_option": correct_option,
                "correct_answer": answers[correct_option - 1],
            }
        )

    if test["level_score"] == 5:
        if test["level"] < 5 and test_levels[test["level"] + 1]:
            test["level"] += 1
            test["level_score"] = 0
            feedback += f"\n\nПереходим на уровень {test['level']}."
        else:
            test["level_score"] = 0
            feedback += "\n\nСледующего уровня нет, остаёмся на текущем."

    await message.answer(feedback)

    if test["question_number"] >= TOTAL_QUESTIONS:
        await finish_test(message, user_id)
        return

    await ask_question(message, user_id, test)

