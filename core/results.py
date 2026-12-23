"""Checks Gemini's JSON replies before the app relies on them."""

import json
import random


def parse_quiz(raw: str, limit: int) -> list[dict]:
    """Return only well-formed questions, with options in random order."""
    try:
        items = json.loads(raw)["questions"]
    except (ValueError, KeyError, TypeError):
        return []

    questions = []
    for item in items:
        try:
            options = [str(option).strip() for option in item["options"]]
            index = int(item["answer_index"])
            text = item["question"].strip()
            explanation = item["explanation"].strip()
        except (KeyError, TypeError, ValueError, AttributeError):
            continue
        if not text or len(options) != 4 or len(set(options)) != 4:
            continue
        if not all(options) or not 0 <= index < 4:
            continue
        correct = options[index]
        random.shuffle(options)
        questions.append(
            {
                "question": text,
                "options": options,
                "answer": correct,
                "explanation": explanation,
            }
        )
    return questions[:limit]


def parse_improvement(raw: str) -> dict | None:
    try:
        data = json.loads(raw)
        result = {
            "improved": data["improved_answer"].strip(),
            "concern": str(data.get("concern") or "").strip(),
        }
        for name in ("changes", "corrections", "missing_points"):
            result[name] = [str(x).strip() for x in data.get(name) or [] if x]
    except (ValueError, KeyError, TypeError, AttributeError):
        return None
    return result if result["improved"] else None
