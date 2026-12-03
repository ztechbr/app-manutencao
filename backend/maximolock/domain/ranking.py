"""Ranking determinístico de sugestões (contracts/ranking.md). Ordena candidatos; nunca confirma campos."""

import unicodedata
from collections.abc import Iterable, Sequence
from dataclasses import dataclass

from maximolock.domain.people import is_ascii_digits

LIMIT = 3
_CONFUSION = frozenset(
    frozenset(p) for p in [("O", "0"), ("Q", "0"), ("D", "0"), ("I", "1"), ("L", "1"),
                           ("Z", "2"), ("S", "5"), ("G", "6"), ("B", "8")]
)
_TO_DIGIT = {"O": "0", "Q": "0", "D": "0", "I": "1", "L": "1", "Z": "2", "S": "5", "G": "6", "B": "8"}
_TO_LETTER = {"0": "O", "1": "I", "2": "Z", "5": "S", "6": "G", "8": "B"}


@dataclass(frozen=True)
class Candidate:
    id: str
    label: str
    matricula: str | None = None


@dataclass(frozen=True)
class Scored:
    id: str
    score: int


def norm_text(raw: str) -> str:
    decomposed = unicodedata.normalize("NFD", raw)
    stripped = "".join(ch for ch in decomposed if not unicodedata.combining(ch)).upper()
    for sep in ".,;":
        stripped = stripped.replace(sep, " ")
    return " ".join(stripped.split())


def norm_tag(raw: str) -> str:
    return raw.strip().upper()


def fix_tag(q: str) -> str:
    patterns = {2: "LD", 5: "LDLDD"}
    pattern = patterns.get(len(q), "LDLDDL" if len(q) >= 6 else "")
    out = []
    for i, ch in enumerate(q):
        expected = pattern[i] if i < len(pattern) else ""
        if expected == "D":
            out.append(_TO_DIGIT.get(ch, ch))
        elif expected == "L":
            out.append(_TO_LETTER.get(ch, ch))
        else:
            out.append(ch)
    return "".join(out)


def weighted_osa(a: str, b: str, confusion: bool) -> int:
    rows, cols = len(a) + 1, len(b) + 1
    d = [[0] * cols for _ in range(rows)]
    for i in range(rows):
        d[i][0] = 2 * i
    for j in range(cols):
        d[0][j] = 2 * j
    for i in range(1, rows):
        for j in range(1, cols):
            if a[i - 1] == b[j - 1]:
                sub = 0
            elif confusion and frozenset((a[i - 1], b[j - 1])) in _CONFUSION:
                sub = 1
            else:
                sub = 2
            best = min(d[i - 1][j] + 2, d[i][j - 1] + 2, d[i - 1][j - 1] + sub)
            if i > 1 and j > 1 and a[i - 1] == b[j - 2] and a[i - 2] == b[j - 1]:
                best = min(best, d[i - 2][j - 2] + 2)
            d[i][j] = best
    return d[rows - 1][cols - 1]


def similarity_score(q: str, c: str, confusion: bool) -> int:
    m = max(len(q), len(c))
    if m == 0:
        return 0
    d2 = weighted_osa(q, c, confusion)
    if 10 * (2 * m - d2) >= 12 * m:
        return (700 * (2 * m - d2)) // (2 * m)
    return 0


def score_tag(query: str, code: str) -> int:
    q, c = norm_tag(query), norm_tag(code)
    if not q:
        return 0
    if c == q:
        return 1000
    if fix_tag(q) == c:
        return 900
    if len(q) >= 2 and c.startswith(q):
        return 800 - (len(c) - len(q))
    return similarity_score(q, c, confusion=True)


def _tokens_in_order(query_tokens: Sequence[str], name_tokens: Sequence[str]) -> bool:
    pos = 0
    for token in query_tokens:
        while pos < len(name_tokens) and not name_tokens[pos].startswith(token):
            pos += 1
        if pos == len(name_tokens):
            return False
        pos += 1
    return True


def score_person(query: str, name: str, matricula: str | None) -> int:
    raw = query.strip()
    if not raw:
        return 0
    if is_ascii_digits(raw):
        if matricula is None or len(raw) > 4:
            return 0
        if raw == matricula:
            return 1000 if len(raw) == 4 else 0
        return 800 - (4 - len(raw)) if matricula.startswith(raw) and len(raw) < 4 else 0
    q, n = norm_text(raw), norm_text(name)
    if not q:
        return 0
    if q == n:
        return 1000
    qt, nt = q.split(" "), n.split(" ")
    if _tokens_in_order(qt, nt):
        return 850 - 10 * (len(nt) - len(qt))
    return similarity_score(q, n, confusion=False)


def _rank(scored: Iterable[tuple[int, str, str]], limit: int) -> list[Scored]:
    kept = [s for s in scored if s[0] > 0]
    kept.sort(key=lambda s: (-s[0], s[1], s[2]))
    return [Scored(id=s[2], score=s[0]) for s in kept[:limit]]


def rank_tags(query: str, catalog: Iterable[Candidate], limit: int = LIMIT) -> list[Scored]:
    return _rank(((score_tag(query, c.label), norm_tag(c.label), c.id) for c in catalog), limit)


def rank_people(query: str, catalog: Iterable[Candidate], limit: int = LIMIT) -> list[Scored]:
    return _rank(
        ((score_person(query, c.label, c.matricula), norm_text(c.label), c.id) for c in catalog), limit
    )
