"""The shape of the JSON that Gemini must return."""

from pydantic import BaseModel


class Question(BaseModel):
    question: str
    options: list[str]
    answer_index: int
    explanation: str


class Quiz(BaseModel):
    questions: list[Question]


class Improvement(BaseModel):
    improved_answer: str
    changes: list[str]
    corrections: list[str]
    missing_points: list[str]
    concern: str
