import os

import pandas as pd
import streamlit as st

try:
    os.environ["GROQ_API_KEY"] = st.secrets["GROQ_API_KEY"]
except Exception:
    pass  # no secret: use local Ollama

import db
from interview import grade, pick_question, questions

st.title("DSA Interview Prep")

topics = sorted({q["topic"] for q in questions})
choice = st.sidebar.selectbox("Topic", ["All"] + topics)
topic = None if choice == "All" else choice


def new_question():
    st.session_state.q = pick_question(topic)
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
            st.session_state.result = grade(q, answer)
        except Exception as e:
            st.session_state.result = None
            st.error(f"Couldn't grade that, please submit again. ({e})")

if st.session_state.result:
    result, points = st.session_state.result
    st.metric("Score", f"{points}/10")
    st.write(result.comment)
    st.info(f"Reference: {q['reference']}")

st.button("Next question", on_click=new_question)

latest, _ = db.history()
rows = [(x["topic"], latest[x["id"]]) for x in questions if x["id"] in latest]
if rows:
    st.sidebar.subheader("Average score by topic")
    df = pd.DataFrame(rows, columns=["topic", "score"])
    st.sidebar.bar_chart(df.groupby("topic")["score"].mean())