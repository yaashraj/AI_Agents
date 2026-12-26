# AI Interview Prep Agent

A DSA interview coach that asks questions, grades answers with a local LLM
and brings back weak topics. It runs on your own machine, with no API cost.

![App screenshot](docs/screenshot.png)

## Features
- 50 DSA questions across arrays, trees, graphs, dynamic programming and more
- Structured grading: the model returns checks, the code computes the score
- Agent loop: the model picks a question through tool calling, with a code fallback
- Progress saved in SQLite, with a topic filter and chart in the web app
- Follow-up questions in the terminal version

## How it works
1. A question is chosen based on past scores.
2. The model checks the answer against a reference and returns JSON.
3. Python validates the JSON, checks for a complexity mention and scores it.
4. The score is saved and shapes the next question.

## Grading evaluation
Eight hand-labelled answers across three questions:

| Change | Accuracy |
|---|---|
| Baseline, llama3.2:3b | 4/8 |
| Reason field and clearer prompt | 6/8 |
| Switched to qwen2.5:3b | 7/8 |

This is a small test set, so treat the numbers as indicative.

## Tech stack
Python, Ollama (qwen2.5:3b), Pydantic, SQLite, Streamlit

## Setup (Windows PowerShell)
Install Python and Ollama, then:

    python -m venv .venv
    .venv\Scripts\Activate.ps1
    pip install -r requirements.txt
    ollama pull qwen2.5:3b

## Run

    streamlit run src\app.py    # web app
    python src\agent.py         # agent in the terminal
    python src\evaluate.py      # grading evaluation