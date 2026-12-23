import streamlit as st

from core.prompts import DIFFICULTY, QUIZ_SYSTEM, quiz_prompt
from core.results import parse_quiz
from core.schemas import Quiz
from core.ui import ask
from core.validation import check_notes


def move(step):
    st.session_state["quiz"]["index"] += step


def finish():
    quiz = st.session_state["quiz"]
    missing = [str(n + 1) for n, a in enumerate(quiz["answers"]) if a is None]
    if missing:
        quiz["warning"] = "Answer these questions first: " + ", ".join(missing)
    else:
        quiz["done"] = True


def retry():
    quiz = st.session_state["quiz"]
    quiz.update(answers=[None] * len(quiz["questions"]), index=0, done=False)
    quiz["attempt"] += 1


st.title("Quiz")
st.write("Test yourself on your own notes.")

notes = st.text_area(
    "Your notes",
    key="quiz_notes",
    height=220,
    placeholder="Paste the material you want to be tested on.",
)
count = st.slider("Number of questions", 3, 10, key="quiz_count")
level = st.radio("Difficulty", list(DIFFICULTY), key="quiz_level", horizontal=True)

if st.button("Create quiz", type="primary"):
    problem = check_notes(notes)
    if problem:
        st.warning(problem)
    else:
        raw = ask(
            "Writing your questions",
            quiz_prompt(notes, count, level),
            QUIZ_SYSTEM,
            Quiz,
        )
        if raw:
            questions = parse_quiz(raw, count)
            if not questions:
                st.error("The quiz came back incomplete. Create it again.")
            else:
                number = st.session_state.get("quiz_number", 0) + 1
                st.session_state["quiz_number"] = number
                st.session_state["quiz"] = {
                    "number": number,
                    "attempt": 0,
                    "questions": questions,
                    "answers": [None] * len(questions),
                    "index": 0,
                    "done": False,
                    "requested": count,
                }

quiz = st.session_state.get("quiz")
if not quiz:
    st.stop()

st.divider()
questions = quiz["questions"]
total = len(questions)
if total < quiz["requested"]:
    st.info(f"These notes gave {total} usable questions, not {quiz['requested']}.")

if not quiz["done"]:
    i = quiz["index"]
    st.caption(f"Question {i + 1} of {total}")
    widget_key = f"q_{quiz['number']}_{quiz['attempt']}_{i}"
    st.session_state[widget_key] = st.session_state.get(
        widget_key, quiz["answers"][i]
    )
    quiz["answers"][i] = st.radio(
        questions[i]["question"],
        questions[i]["options"],
        index=None,
        key=widget_key,
    )
    left, right = st.columns(2)
    left.button("Previous question", on_click=move, args=(-1,), disabled=i == 0)
    if i < total - 1:
        right.button("Next question", on_click=move, args=(1,))
    else:
        right.button("Finish quiz", type="primary", on_click=finish)
    if "warning" in quiz:
        st.warning(quiz.pop("warning"))
else:
    score = sum(a == q["answer"] for q, a in zip(questions, quiz["answers"]))
    st.subheader(f"You scored {score} out of {total}")
    report = [f"# Quiz result: {score} out of {total}"]
    for n, (q, chosen) in enumerate(zip(questions, quiz["answers"]), start=1):
        verdict = "Correct" if chosen == q["answer"] else "Incorrect"
        block = (
            f"**{n}. {q['question']}**\n\n"
            f"{verdict}. Your answer: {chosen}\n\n"
            f"Correct answer: {q['answer']}\n\n{q['explanation']}"
        )
        report.append(block)
        with st.container(key=f"reading_quiz_{n}"):
            st.markdown(block)
    st.button("Try these questions again", on_click=retry)
    st.download_button(
        "Download results",
        "\n\n".join(report),
        file_name="quiz-results.md",
        on_click="ignore",
    )
    st.caption("AI can make mistakes. Check doubtful answers against your notes.")
