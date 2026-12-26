import os

import pandas as pd
import streamlit as st

try:
    os.environ["GROQ_API_KEY"] = st.secrets["GROQ_API_KEY"]
except Exception:
    pass  # no secret: use local Ollama

from interview import grade, pick_question, questions

st.title("DSA Interview Prep")

topics = sorted({q["topic"] for q in questions})
choice = st.sidebar.selectbox("Topic", ["All"] + topics)
topic = None if choice == "All" else choice


# Scores live in this browser session only, so visitors don't share history
scores = st.session_state.setdefault("scores", {})


def new_question():
    current = st.session_state.get("q")
    history = (st.session_state.scores, current["id"] if current else None)
    st.session_state.q = pick_question(topic, history)
    st.session_state.result = None
    st.session_state.round = st.session_state.get("round", 0) + 1


if "q" not in st.session_state or st.session_state.topic != topic:
    st.session_state.topic = topic
    new_question()

q = st.session_state.q
st.subheader(q["question"])
st.caption(q["topic"])
answer = st.text_area("Your answer", key=f"answer_{st.session_state.round}")

if st.button("Submit") and answer.strip():
    with st.spinner("Evaluating..."):
        try:
            st.session_state.result = grade(q, answer, save=False)
            scores[q["id"]] = st.session_state.result[1]
        except Exception as e:
            st.session_state.result = None
            if getattr(e, "status_code", None) == 429:
                st.warning("The free grading limit is reached. Please try again later.")
            else:
                print("Grading error:", repr(e))   # shows in Manage app logs
                st.error("Couldn't grade that. Please submit again.")

if st.session_state.result:
    result, points = st.session_state.result
    st.metric("Score", f"{points}/10")
    st.write(result.comment)
    st.info(f"Reference: {q['reference']}")

st.button("Next question", on_click=new_question)

rows = [(x["topic"], scores[x["id"]]) for x in questions if x["id"] in scores]
if rows:
    st.sidebar.subheader("Average score by topic")
    df = pd.DataFrame(rows, columns=["topic", "score"])
    st.sidebar.bar_chart(df.groupby("topic")["score"].mean())