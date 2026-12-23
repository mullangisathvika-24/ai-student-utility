"""Shows answers as HTML, marking the words that changed."""

import difflib
import html
import re

REMOVED = "color:#B3362D;text-decoration:line-through"
ADDED = "color:#1F4E8C;text-decoration:underline"


def _words(text: str) -> list[str]:
    return re.findall(r"\n|[^\s]+", text.replace("\r\n", "\n"))


def _join(words: list[str]) -> str:
    return " ".join("<br>" if w == "\n" else html.escape(w) for w in words)


def _box(inner: str) -> str:
    return f'<div class="answer">{inner}</div>'


def plain(text: str) -> str:
    return _box(html.escape(text).replace("\n", "<br>"))


def marked_changes(original: str, improved: str) -> str:
    old, new = _words(original), _words(improved)
    matcher = difflib.SequenceMatcher(None, old, new, autojunk=False)
    parts = []
    for tag, i1, i2, j1, j2 in matcher.get_opcodes():
        if tag == "equal":
            parts.append(_join(old[i1:i2]))
            continue
        if i2 > i1:
            parts.append(f'<del style="{REMOVED}">{_join(old[i1:i2])}</del>')
        if j2 > j1:
            parts.append(f'<ins style="{ADDED}">{_join(new[j1:j2])}</ins>')
    return _box(" ".join(parts))
