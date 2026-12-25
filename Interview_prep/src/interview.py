import json
from pathlib import Path

import ollama
from pydantic import BaseModel

import db

import re

MODEL = "llama3.2:3b"

questions = json.loads(
    (Path(__file__).parent / "questions.json").read_text(encoding="utf-8"))


class Feedback(BaseModel):
    comment: str
    approach_works: bool
    is_optimal: bool
    mentions_complexity: bool
    follow_up: str


def evaluate(question, reference, answer):
    response = ollama.chat(
        model=MODEL,
        messages=[
            {"role": "system", "content":
                "You are a fair DSA interviewer. Judge only the candidate's answer, "
                "not the reference. Accept any correct approach. "
                "is_optimal is true only if the answer uses the best approach "
                "in the reference. Do not require algorithm names."},
            {"role": "user", "content":
                f"Question: {question}\nReference: {reference}\n"
                f"Candidate answer: {answer}"},
        ],
        format=Feedback.model_json_schema(),
        options={"temperature": 0},
    )
    return Feedback.model_validate_json(response["message"]["content"])


def score(f):
    if not f.approach_works:
        return 2
    return 6 + 2 * f.is_optimal + 2 * f.mentions_complexity


def run_question(q):
    print(f"\n[{q['topic']}] {q['question']}")
    answer = input("Your answer (or 'quit'): ").strip()
    while not answer:
        answer = input("Please type an answer (or 'quit'): ").strip()
    if answer.lower() == "quit":
        return None

    result = evaluate(q["question"], q["reference"], answer)
    result.mentions_complexity = bool(
        re.search(r"\bO\s*\(|\b(linear|constant) (time|space)", answer, re.I))
    points = score(result)
    db.save(q["id"], points)
    print(f"\nScore: {points}/10")
    print("Feedback:", result.comment)
    print("Reference:", q["reference"])
    print("Follow-up (think about it):", result.follow_up)
    return points


def pick_question():
    latest, last_id = db.history()
    choices = [q for q in questions if q["id"] != last_id] or questions
    return min(choices, key=lambda q: latest.get(q["id"], -1))


if __name__ == "__main__":
    run_question(pick_question())