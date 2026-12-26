import json
from pathlib import Path

import ollama
from pydantic import BaseModel

import db

import re
import os

MODEL = "qwen2.5:3b"

client = ollama.Client(timeout=120)

questions = json.loads(
    (Path(__file__).parent / "questions.json").read_text(encoding="utf-8"))


class Feedback(BaseModel):
    reason: str
    approach_works: bool
    is_optimal: bool
    mentions_complexity: bool
    comment: str
    follow_up: str


def evaluate(question, reference, answer, temperature=0):
    system = (
        "You are a fair DSA interviewer. Judge only the candidate's answer. "
        "First write reason: one sentence on whether that method solves the question. "
        "approach_works is true if the method gives a correct result, even if slower. "
        "It is false if the method is wrong or skips a necessary step. "
        "is_optimal is true only if it is the Best approach in the reference. "
        "Keep reason and comment under 30 words. No code.")
    user = (f"Question: {question}\nReference: {reference}\n"
            f"Candidate answer: {answer}")
    messages = [{"role": "system", "content": system},
                {"role": "user", "content": user}]

    if os.getenv("GROQ_API_KEY"):
        from groq import Groq
        messages[0]["content"] += (
            f" Reply in JSON matching this schema: {json.dumps(Feedback.model_json_schema())}")
        response = Groq().chat.completions.create(
            model="openai/gpt-oss-20b", messages=messages,
            response_format={"type": "json_object"},
            reasoning_effort="low", temperature=temperature,
            max_completion_tokens=1000)
        content = response.choices[0].message.content
    else:
        response = client.chat(
            model=MODEL, messages=messages,
            format=Feedback.model_json_schema(),
            options={"temperature": temperature, "num_predict": 800})
        content = response["message"]["content"]
    return Feedback.model_validate_json(content)

def safe_evaluate(question, reference, answer):
    try:
        return evaluate(question, reference, answer)
    except ValueError:   # includes invalid JSON from the model
        return evaluate(question, reference, answer + " ")

def score(f):
    if not f.approach_works:
        return 2
    return 6 + 2 * f.is_optimal + 2 * f.mentions_complexity

def ask_follow_up(q, answer, follow_up):
    reply = input("\nAnswer the follow-up (Enter to skip): ").strip()
    if not reply:
        return
    try:
        response = client.chat(
            model=MODEL,
            messages=[
                {"role": "system", "content":
                    "You are a DSA interviewer. Say if the follow-up answer is "
                    "right and what is missing, in under 80 words."},
                {"role": "user", "content":
                    f"Question: {q['question']}\nReference: {q['reference']}\n"
                    f"First answer: {answer}\nFollow-up: {follow_up}\n"
                    f"Follow-up answer: {reply}"},
            ],
            options={"temperature": 0, "num_predict": 200},
        )
        print("Follow-up feedback:", response["message"]["content"])
    except Exception as e:
        print("Could not check the follow-up:", e)

def grade(q, answer, save=True):
    result = safe_evaluate(q["question"], q["reference"], answer)
    result.mentions_complexity = bool(
        re.search(r"\bO\s*\(|\b(linear|constant) (time|space)", answer, re.I))
    points = score(result)
    if save:
        db.save(q["id"], points)
    return result, points

def run_question(q):
    print(f"\n[{q['topic']}] {q['question']}")
    answer = input("Your answer (or 'quit'): ").strip()
    while not answer:
        answer = input("Please type an answer (or 'quit'): ").strip()
    if answer.lower() == "quit":
        return None

    print("Evaluating...")
    try:
        result, points = grade(q, answer)
    except Exception as e:
        print("Could not evaluate this answer:", e)
        return 0
    print(f"\nScore: {points}/10")
    print("Feedback:", result.comment)
    print("Reference:", q["reference"])
    print("Follow-up (think about it):", result.follow_up)
    ask_follow_up(q, answer, result.follow_up)
    return points


def pick_question(topic=None, history=None):
    latest, last_id = history or db.history()
    pool = [q for q in questions if topic in (None, q["topic"])]
    choices = [q for q in pool if q["id"] != last_id] or pool
    return min(choices, key=lambda q: latest.get(q["id"], -1))


if __name__ == "__main__":
    run_question(pick_question())