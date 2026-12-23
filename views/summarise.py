import streamlit as st

from core.prompts import LENGTHS, SUMMARY_SYSTEM, summary_prompt
from core.ui import ask
from core.validation import MAX_NOTE_WORDS, MIN_NOTE_WORDS, check_notes

st.title("Summarise")
st.write("Turn your notes into a summary you can revise from.")

notes = st.text_area(
    "Your notes",
    key="notes",
    height=320,
    placeholder="Paste a section of your notes or textbook here.",
    help=f"Between {MIN_NOTE_WORDS} and {MAX_NOTE_WORDS:,} words.",
)
length = st.radio("Length", list(LENGTHS), key="summary_length", horizontal=True)
source = (notes, length)

if st.button("Summarise notes", type="primary"):
    problem = check_notes(notes)
    previous = st.session_state.get("summary")
    if problem:
        st.warning(problem)
    elif not previous or previous["source"] != source:
        text = ask(
            "Summarising your notes", summary_prompt(notes, length), SUMMARY_SYSTEM
        )
        if text:
            st.session_state["summary"] = {"text": text, "source": source}

summary = st.session_state.get("summary")
if summary:
    st.divider()
    if summary["source"] != source:
        st.info("You changed the notes or length. Summarise again to update.")
    with st.container(key="reading_summary"):
        st.markdown(summary["text"])
    st.download_button(
        "Download summary",
        summary["text"],
        file_name="summary.md",
        on_click="ignore",
    )
    st.caption("Based on your notes. AI can make mistakes, so check key facts.")
