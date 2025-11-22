from difflib import SequenceMatcher

def evaluate_answer(expected, user_answer):
    """
    Compare expected and user answer, return score (1 or 0) and difficulty level.
    Uses a similarity ratio — accepts answers with 85%+ similarity.
    """
    expected = expected.strip().lower()
    user_answer = user_answer.strip().lower()

    similarity = SequenceMatcher(None, expected, user_answer).ratio()
    score = 1 if similarity >= 0.85 else 0  # 85% threshold, you can tune this

    difficulty = "easy" if len(expected) < 15 else "medium" if len(expected) < 30 else "hard"

    return score, difficulty
