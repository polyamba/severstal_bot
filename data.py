import json
from pathlib import Path

QUESTIONS_PATH = Path(__file__).resolve().parent / "questions.json"

questions = json.loads(QUESTIONS_PATH.read_text(encoding="utf-8"))
test_levels = {1: [], 2: [], 3: [], 4: [], 5: []}

for question in questions:
    level = int(question["difficulty_level"])
    test_levels[level].append(question)
