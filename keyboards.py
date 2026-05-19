from aiogram.types import KeyboardButton, ReplyKeyboardMarkup


def keyboard(rows):
    return ReplyKeyboardMarkup(
        keyboard=[[KeyboardButton(text=text) for text in row] for row in rows],
        resize_keyboard=True,
    )


def answer_keyboard(answer_count):
    buttons = [str(number) for number in range(1, answer_count + 1)]
    rows = [buttons[i:i + 2] for i in range(0, len(buttons), 2)]
    return keyboard(rows)

