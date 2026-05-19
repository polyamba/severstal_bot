from os import getenv

from dotenv import load_dotenv

load_dotenv()

TOKEN = getenv("BOT_TOKEN")
OLLAMA_API_KEY = getenv("OLLAMA_API_KEY")
OLLAMA_MODEL = getenv("OLLAMA_MODEL", "gpt-oss:120b")
START_TEST_BUTTON = "Перейти к тестированию"
TOTAL_QUESTIONS = 20

if not OLLAMA_API_KEY:
    raise ValueError("Переменная OLLAMA_API_KEY не найдена.")

