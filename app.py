
import os
import re
import streamlit as st
from dotenv import load_dotenv
from google import genai
from google.genai import types

# --------------------------------------------------
# CONFIGURATION
# --------------------------------------------------

load_dotenv()

st.set_page_config(
    page_title="Study Workspace",
    page_icon="📚",
    layout="centered"
)

API_KEY = os.getenv("GEMINI_API_KEY") or os.getenv("GOOGLE_API_KEY")
MODEL = os.getenv("GEMINI_MODEL", "gemini-2.5-flash")

# --------------------------------------------------
# SESSION STATE
# --------------------------------------------------

DEFAULTS = {
    "notes": "",
    "summary_length": "Brief",
    "quiz_notes": "",
    "quiz_count": 5,
    "quiz_level": "Medium",
    "ans_question": "",
    "ans_original": "",
    "ans_marks": 5,
    "concept": "",
    "subject": "",
    "learner_level": "New to it",
    "results": {},
}

for key, value in DEFAULTS.items():
    if key not in st.session_state:
        st.session_state[key] = value

# --------------------------------------------------
# GEMINI CLIENT
# --------------------------------------------------

@st.cache_resource
def get_client(api_key):
    return genai.Client(api_key=api_key)


def generate(prompt):
    """Generate AI output with basic error handling."""

    if not API_KEY:
        st.error(
            "Gemini API key not found. "
            "Add GEMINI_API_KEY to your .env file."
        )
        return None

    try:
        client = get_client(API_KEY)

        response = client.models.generate_content(
            model=MODEL,
            contents=prompt,
            config=types.GenerateContentConfig(
                temperature=0.4,
                max_output_tokens=3000
            )
        )

        result = response.text

        if not result or not result.strip():
            st.error("The AI returned an empty response. Please try again.")
            return None

        return result.strip()

    except Exception as error:
        message = str(error).lower()

        if "api key" in message or "unauthorized" in message or "403" in message:
            st.error("API authentication failed. Check your Gemini API key.")
        elif "429" in message or "quota" in message or "resource_exhausted" in message:
            st.error("Gemini API quota or rate limit reached. Please try later.")
        elif "timeout" in message or "connection" in message:
            st.error("Connection problem. Check your internet and try again.")
        elif "404" in message or "not found" in message:
            st.error("The selected Gemini model is unavailable. Check GEMINI_MODEL.")
        else:
            st.error(f"AI request failed: {error}")

        return None


def save_result(name, content):
    st.session_state.results[name] = content


def show_result(name):
    result = st.session_state.results.get(name)

    if result:
        st.markdown("---")
        st.markdown("### Your result")
        st.markdown(result)

        filename = re.sub(r"[^a-z0-9]+", "_", name.lower()).strip("_")
        st.download_button(
            "Download result",
            data=result,
            file_name=f"{filename}.txt",
            mime="text/plain",
            key=f"download_{name}"
        )


def validate_text(value, label):
    if not value or not value.strip():
        st.warning(f"Please enter {label}.")
        return False

    if len(value.strip()) < 5:
        st.warning(f"Please provide a little more detail in {label}.")
        return False

    return True


# --------------------------------------------------
# SIDEBAR
# --------------------------------------------------

st.sidebar.title("📚 Study Workspace")
st.sidebar.caption("Your AI-powered study companion")

page = st.sidebar.radio(
    "Choose a tool",
    [
        "Summarise",
        "Quiz",
        "Improve Answer",
        "Explain"
    ]
)

st.sidebar.divider()
st.sidebar.caption("Powered by Gemini AI")

# --------------------------------------------------
# SUMMARISE
# --------------------------------------------------

if page == "Summarise":

    st.title("Summarise")
    st.write("Turn your notes into a summary you can revise from.")

    notes = st.text_area(
        "Your notes",
        key="notes",
        height=230,
        placeholder="Paste your study notes here..."
    )

    length = st.radio(
        "Summary length",
        ["Brief", "Detailed"],
        horizontal=True,
        key="summary_length"
    )

    if st.button("Summarise", type="primary", use_container_width=True):

        if validate_text(notes, "your notes"):

            prompt = f"""
You are an academic study assistant.

Summarise the following student notes.

Requirements:
- Use only information from the supplied notes.
- Preserve important definitions, facts and concepts.
- Use clear headings and bullet points.
- Make the result easy to revise.
- Do not invent facts.

Summary length: {length}

STUDENT NOTES:
{notes}

Return the summary in readable Markdown.
"""

            with st.spinner("Preparing your summary..."):
                result = generate(prompt)

            if result:
                save_result("summary", result)

    show_result("summary")


# --------------------------------------------------
# QUIZ
# --------------------------------------------------

elif page == "Quiz":

    st.title("Quiz")
    st.write("Test your understanding with questions from your notes.")

    notes = st.text_area(
        "Paste your notes",
        key="quiz_notes",
        height=220,
        placeholder="Paste the content you want to practise..."
    )

    col1, col2 = st.columns(2)

    with col1:
        count = st.selectbox(
            "Number of questions",
            [3, 5, 7, 10],
            key="quiz_count"
        )

    with col2:
        level = st.selectbox(
            "Difficulty",
            ["Easy", "Medium", "Hard"],
            key="quiz_level"
        )

    if st.button("Generate Quiz", type="primary", use_container_width=True):

        if validate_text(notes, "your notes"):

            prompt = f"""
You are an educational quiz creator.

Create exactly {count} multiple-choice questions.
Difficulty: {level}

Use only the supplied notes.

For every question:
1. Give four options labelled A, B, C and D.
2. Identify the correct answer.
3. Explain briefly why it is correct.

Do not introduce unsupported topics.

STUDENT NOTES:
{notes}

Use a clear numbered format.
"""

            with st.spinner("Generating your quiz..."):
                result = generate(prompt)

            if result:
                save_result("quiz", result)

    show_result("quiz")


# --------------------------------------------------
# IMPROVE ANSWER
# --------------------------------------------------

elif page == "Improve Answer":

    st.title("Improve Answer")
    st.write("Improve your written answers and identify missing points.")

    question = st.text_area(
        "Question",
        key="ans_question",
        height=100,
        placeholder="Enter the question..."
    )

    answer = st.text_area(
        "Your original answer",
        key="ans_original",
        height=190,
        placeholder="Paste or write your answer..."
    )

    marks = st.selectbox(
        "Expected marks",
        [2, 5, 10, 15],
        key="ans_marks"
    )

    if st.button("Improve Answer", type="primary", use_container_width=True):

        if validate_text(question, "the question") and validate_text(answer, "your answer"):

            prompt = f"""
You are an academic answer improvement assistant.

Improve the student's answer for an examination.

QUESTION:
{question}

ORIGINAL ANSWER:
{answer}

EXPECTED MARKS:
{marks}

Provide these sections:

1. Improved Answer
Write a clear, accurate, well-structured answer appropriate for {marks} marks.

2. Important Corrections
Identify mistakes or unclear statements in the original answer.

3. Missing Points
Identify important points that could improve the answer.

4. Improvement Suggestions
Give practical suggestions for writing a better examination answer.

Do not invent facts. Clearly indicate uncertainty.
"""

            with st.spinner("Improving your answer..."):
                result = generate(prompt)

            if result:
                save_result("improve", result)

    show_result("improve")


# --------------------------------------------------
# EXPLAIN
# --------------------------------------------------

elif page == "Explain":

    st.title("Explain")
    st.write("Understand difficult concepts through simple explanations.")

    concept = st.text_area(
        "What do you want explained?",
        key="concept",
        height=120,
        placeholder="Enter a topic or concept..."
    )

    subject = st.text_input(
        "Subject (optional)",
        key="subject",
        placeholder="e.g. Computer Networks"
    )

    level = st.selectbox(
        "Your understanding level",
        ["New to it", "Basic", "Intermediate"],
        key="learner_level"
    )

    if st.button("Explain Concept", type="primary", use_container_width=True):

        if validate_text(concept, "a concept"):

            prompt = f"""
You are a friendly and knowledgeable teacher.

Explain this concept to a student.

CONCEPT:
{concept}

SUBJECT:
{subject if subject.strip() else "Not specified"}

STUDENT LEVEL:
{level}

Use this structure:

1. Simple Definition
Explain what it means in easy language.

2. Detailed Explanation
Explain how it works step by step.

3. Real-Life Example
Give an understandable example.

4. Important Points
List the key points to remember.

5. Quick Revision
Give a short revision summary.

Use simple language, accurate information and useful examples.
Avoid unnecessary complexity.
"""

            with st.spinner("Preparing your explanation..."):
                result = generate(prompt)

            if result:
                save_result("explain", result)

    show_result("explain")


# --------------------------------------------------
# FOOTER
# --------------------------------------------------

st.divider()
st.caption("Study Workspace · AI-powered student learning assistant")
