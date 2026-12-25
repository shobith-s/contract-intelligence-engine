"""Deterministic legal query expansion and preamble intent detection."""

from __future__ import annotations

_EXPANSION_RULES: list[tuple[tuple[str, ...], str]] = [
    (
        ("parties", "who are the parties"),
        "agreement entered into between corporation inc llc company party",
    ),
    (
        ("take effect", "effective"),
        "effective date made as of dated execution",
    ),
    (
        ("expire", "expiration"),
        "expiration term initial term years months anniversary end",
    ),
    (
        ("renew", "renewal", "automatically"),
        "renew renewal automatically successive additional term notice",
    ),
    (
        ("terminate", "termination", "convenience"),
        "terminate termination convenience prior written notice days",
    ),
    (
        ("liability", "limit", "cap"),
        "limitation of liability aggregate cap damages exceed fees paid",
    ),
    (
        ("exception", "exceptions", "uncapped"),
        (
            "except notwithstanding indemnification confidentiality "
            "gross negligence willful misconduct"
        ),
    ),
    (
        ("govern", "governs", "law"),
        "governing law governed by construed laws state jurisdiction",
    ),
    (
        ("assign", "assigned", "assignment"),
        "assign assignment transfer prior written consent change of control",
    ),
    (
        ("non-compete", "non compete", "compete"),
        "non-compete compete competitive restriction covenant",
    ),
    (
        ("exclusivity", "exclusive"),
        "exclusive exclusivity sole right",
    ),
]


def expand_legal_query(query: str) -> str:
    """Append domain-specific commercial contract terms matching plain-English intent."""
    lowered = query.lower()
    additions: list[str] = []
    for triggers, expansion in _EXPANSION_RULES:
        if any(t in lowered for t in triggers):
            additions.append(expansion)
    if not additions:
        return query
    return f"{query} {' '.join(additions)}"


def is_preamble_query(query: str) -> bool:
    """Return True for questions whose answers typically appear on Page 1."""
    lowered = query.lower()
    return any(
        phrase in lowered
        for phrase in ("parties", "take effect", "effective date", "entered into")
    )
