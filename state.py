users = {}


def create_user_state():
    return {
        "state": "wait_id",
        "employee_id": "",
        "test": None,
    }


def create_test_state():
    return {
        "level": 1,
        "question_number": 0,
        "score": 0,
        "level_score": 0,
        "mistakes": [],
        "current_question": None,
    }

