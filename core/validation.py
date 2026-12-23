"""Checks on student input, run before anything is sent to Gemini."""

MIN_NOTE_WORDS = 50
MAX_NOTE_WORDS = 5000
MAX_ANSWER_WORDS = 1000


def check_notes(notes: str) -> str | None:
    """Return a message explaining the problem, or None if the notes are fine."""
    words = len(notes.split())
    if words == 0:
        return "Paste your notes first."
    if words < MIN_NOTE_WORDS:
        return (
            f"Your notes have {words} words. Add at least {MIN_NOTE_WORDS} "
            "so there is enough to work with."
        )
    if words > MAX_NOTE_WORDS:
        return (
            f"Your notes have {words:,} words. The limit is {MAX_NOTE_WORDS:,}, "
            "so work on one section at a time."
        )
    return None


def check_answer(question: str, answer: str) -> str | None:
    if not question.strip():
        return "Enter the question you were answering."
    if len(question.split()) > 200:
        return "Shorten the question to 200 words or fewer."
    if not answer.strip():
        return "Enter your answer."
    words = len(answer.split())
    if words < 5:
        return "Write at least 5 words so there is an answer to improve."
    if words > MAX_ANSWER_WORDS:
        return f"Your answer has {words:,} words. The limit is {MAX_ANSWER_WORDS:,}."
    return None


def check_concept(concept: str) -> str | None:
    if not any(character.isalnum() for character in concept):
        return "Enter the concept you want explained."
    if len(concept.split()) > 30:
        return "Name one concept in 30 words or fewer."
    return None
