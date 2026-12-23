import streamlit as st

from core.markup import marked_changes, plain
from core.prompts import IMPROVE_SYSTEM, improve_prompt
from core.results import parse_improvement
from core.schemas import Improvement
from core.ui import ask, bullets
from core.validation import check_answer

st.title("Improve answer")
st.write("See how your answer could be clearer and what it leaves out.")

question = st.text_area("Question", key="ans_question", height=90)
answer = st.text_area("Your answer", key="ans_original", height=220)
marks = st.number_input(
    "Marks (optional)", min_value=1, max_value=50, value=None, step=1, key="ans_marks"
)
source = (question, answer, marks)

if st.button("Improve answer", type="primary"):
    problem = check_answer(question, answer)
    previous = st.session_state.get("improvement")
    if problem:
        st.warning(problem)
    elif not previous or previous["source"] != source:
        raw = ask(
            "Reading your answer",
            improve_prompt(question, answer, marks),
            IMPROVE_SYSTEM,
            Improvement,
        )
        if raw:
            result = parse_improvement(raw)
            if result:
                result.update(source=source, original=answer)
                st.session_state["improvement"] = result
            else:
                st.error("The reply came back incomplete. Try again.")

result = st.session_state.get("improvement")
if result:
    st.divider()
    if result["source"] != source:
        st.info("You changed your input. Improve the answer again to update.")
    if result["concern"]:
        st.warning(result["concern"])

    left, right = st.columns(2)
    with left:
        st.subheader("Your answer")
        st.html(plain(result["original"]))
    with right:
        st.subheader("Improved answer")
        st.html(plain(result["improved"]))

    st.subheader("What changed")
    st.caption("Removed words are red and struck through. New words are blue.")
    st.html(marked_changes(result["original"], result["improved"]))

    sections = [
        ("Main improvements", result["changes"]),
        ("Factual corrections", result["corrections"]),
        ("Missing points", result["missing_points"]),
    ]
    report = ["# Improved answer", result["improved"]]
    for title, items in sections:
        if items:
            st.subheader(title)
            st.markdown(bullets(items))
            report.append(f"## {title}\n\n{bullets(items)}")

    st.download_button(
        "Download improved answer",
        "\n\n".join(report),
        file_name="improved-answer.md",
        on_click="ignore",
    )
    st.caption(
        "Corrections and missing points come from the AI's general knowledge. "
        "Check them against your course material."
    )
