import ollama
from pydantic import BaseModel

MODEL = "llama3.2:3b"

question = "How do you detect a cycle in a linked list?"
reference = (
    "Best: slow and fast pointers, O(n) time, O(1) space. "
    "Also valid but uses O(n) space: hash set of visited nodes."
)

class Feedback(BaseModel):
    comment: str
    approach_works: bool
    uses_optimal_space: bool
    mentions_complexity: bool
    follow_up: str

def evaluate(answer):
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

print("Question:", question)
result = evaluate(input("Your answer: "))

print(f"\nScore: {score(result)}/10")
print("Feedback:", result.comment)
print("Follow-up:", result.follow_up)
print("\nRaw:", result.model_dump())