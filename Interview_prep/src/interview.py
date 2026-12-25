import ollama
import json
from pathlib import Path
import db
from pydantic import BaseModel

MODEL = "llama3.2:3b"

class Feedback(BaseModel):
    comment: str
    approach_works: bool
    uses_optimal_space: bool
    mentions_complexity: bool
    follow_up: str

def evaluate(question, reference, answer):
    response = ollama.chat(
        model=MODEL,
        messages=[
            {"role": "system", "content":
                "You are a fair DSA interviewer. Judge only the candidate's answer, "
                "not the reference. Accept any correct approach. "
                "Do not require algorithm names."},
            {"role": "user", "content":
                f"Question: {question}\nReference: {reference}\nCandidate answer: {answer}"},
        ],
        format=Feedback.model_json_schema(),
        options={"temperature": 0},
    )
    return Feedback.model_validate_json(response["message"]["content"])

def score(f):
    if not f.approach_works:
        return 2
    return 6 + 2 * f.uses_optimal_space + 2 * f.mentions_complexity

questions = json.loads(
    (Path(__file__).parent / "questions.json").read_text(encoding="utf-8"))

def pick_question():
    avg = db.averages()
    # unanswered first (-1), then lowest average score
    return min(questions, key=lambda q: avg.get(q["id"], -1))

q = pick_question()
print(f"[{q['topic']}] {q['question']}")
result = evaluate(q["question"], q["reference"], input("Your answer: "))
points = score(result)
db.save(q["id"], points)

print(f"\nScore: {points}/10")
print("Feedback:", result.comment)
print("Follow-up:", result.follow_up)