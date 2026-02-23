import time

def evaluate_quiz(answers):
    correct = {"q1": "12", "q2": "manager"}
    score = 0

    for q, ans in answers.items():
        if correct.get(q) == ans.lower():
            score += 1

    return score
