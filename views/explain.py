import streamlit as st

from core.prompts import EXPLAIN_SYSTEM, LEARNERS, explain_prompt
from core.ui import ask
from core.validation import check_concept

st.title("Explain")
st.write("Understand a concept from the basics upwards.")

concept = st.text_input(
    "Concept", key="concept", max_chars=200, placeholder="For example, osmosis"
)
subject = st.text_input(
    "Subject (optional)", key="subject", max_chars=60, placeholder="For example, biology"
)
level = st.radio("Your level", list(LEARNERS), key="learner_level", horizontal=True)
source = (concept, subject, level)

if st.button("Explain concept", type="primary"):
    problem = check_concept(concept)
    previous = st.session_state.get("explanation")
    if problem:
        st.warning(problem)
    elif not previous or previous["source"] != source:
        text = ask(
            "Preparing your explanation",
            explain_prompt(concept.strip(), subject.strip(), level),
            EXPLAIN_SYSTEM,
        )
        if text:
            st.session_state["explanation"] = {"text": text, "source": source}

explanation = st.session_state.get("explanation")
if explanation:
    st.divider()
    if explanation["source"] != source:
        st.info("You changed your input. Explain again to update.")
    with st.container(key="reading_explanation"):
        st.markdown(explanation["text"])
    st.download_button(
        "Download explanation",
        explanation["text"],
        file_name="explanation.md",
        on_click="ignore",
    )
    st.caption("From the AI's general knowledge. Check it against your textbook.")
