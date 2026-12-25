import ollama

import db
from interview import MODEL, questions, run_question


def ask_question(question_id: int) -> str:
    """Ask the candidate the question with this id."""
    return ""  # only describes the tool; main() runs the question


def choose(remaining, latest):
    progress = "\n".join(
        f"id={q['id']} topic={q['topic']} score={latest.get(q['id'], 'new')}"
        for q in remaining)

    reply = ollama.chat(model=MODEL, tools=[ask_question], messages=[
        {"role": "system", "content":
            "You are a DSA coach. Call ask_question for a new or "
            "low-scoring question."},
        {"role": "user", "content": progress},
    ]).message

    for call in reply.tool_calls or []:
        wanted = str(call.function.arguments.get("question_id"))
        for q in remaining:
            if str(q["id"]) == wanted:
                print(f"(agent chose question {wanted})")
                return q

    print("(model gave no valid choice, using fallback)")
    return min(remaining, key=lambda q: latest.get(q["id"], -1))


def main():
    asked = set()
    while len(asked) < min(3, len(questions)):
        latest, _ = db.history()
        remaining = [q for q in questions if q["id"] not in asked]
        q = choose(remaining, latest)
        if run_question(q) is None:
            break
        asked.add(q["id"])
    print("\nSession over.")


if __name__ == "__main__":
    main()