import streamlit as st
from interview import grade, pick_question

st.title("DSA Interview Prep")

if "q" not in st.session_state:
    st.session_state.q = pick_question()
    st.session_state.result = None
q = st.session_state.q

st.subheader(q["question"])
st.caption(q["topic"])
answer = st.text_area("Your answer", key=f"answer_{q['id']}")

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

    if st.button("Next question"):
        del st.session_state[f"answer_{q['id']}"]
        del st.session_state.q
        st.rerun()