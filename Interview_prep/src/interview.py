import ollama

MODEL = "llama3.2:3b"

question = "How do you detect a cycle in a linked list?"
key_points = "Slow and fast pointers; they meet if there is a cycle; O(n) time, O(1) space"

def ask_llm(system, user):
    response = ollama.chat(
        model=MODEL,
        messages=[
            {"role": "system", "content": system},
            {"role": "user", "content": user},
        ],
    )
    return response["message"]["content"]

print("Question:", question)
answer = input("Your answer: ")

system = (
    "You are a DSA interviewer. Compare the answer with the key points. "
    "Say what is correct and what is missing, in under 100 words."
)
user = f"Question: {question}\nKey points: {key_points}\nAnswer: {answer}"

print("\nFeedback:", ask_llm(system, user))