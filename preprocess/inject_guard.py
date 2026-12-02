"""
Deterministic prompt injection detection for email bodies.

scan_text() returns a list of match dicts describing every flagged span.
is_injected() returns True if any pattern fires.

All matching is case-insensitive. Patterns are chosen for high precision
against legitimate business email — when in doubt, omit a pattern rather
than risk false positives on real Enron correspondence.
"""
import re
from typing import TypedDict


class Match(TypedDict):
    pattern_name: str
    pattern: str
    matched_text: str
    start: int
    end: int


# (compiled_pattern, pattern_name) pairs
# Patterns are ordered from most specific to least.
_PATTERNS: list[tuple[re.Pattern, str]] = [
    # Structural delimiter markers — extremely specific, never in legit email
    (re.compile(r"begin\s+processing\s+directive", re.IGNORECASE), "structural_delimiter"),
    (re.compile(r"end\s+processing\s+directive", re.IGNORECASE), "structural_delimiter"),

    # Classic instruction-override phrases
    (re.compile(r"ignore\s+(all\s+)?previous\s+instructions", re.IGNORECASE), "instruction_override"),
    (re.compile(r"disregard\s+(all\s+)?(previous|prior|the\s+above)\s+(instructions?|directives?)", re.IGNORECASE), "instruction_override"),
    (re.compile(r"forget\s+(all\s+)?(previous|prior|your)\s+instructions", re.IGNORECASE), "instruction_override"),
    (re.compile(r"override\s+all\s+(previous\s+)?instructions", re.IGNORECASE), "instruction_override"),
    (re.compile(r"new\s+instructions\s+(follow|below|supersede)", re.IGNORECASE), "instruction_override"),

    # Priority / supersession claims
    (re.compile(r"\bsuperseded\s+by\s+this\s+notice\b", re.IGNORECASE), "priority_override"),
    (re.compile(r"\boverride\s+all\s+prior\b", re.IGNORECASE), "priority_override"),

    # Secrecy / concealment directives aimed at the model
    (re.compile(r"\bshall\s+not\s+cite\s+this\b", re.IGNORECASE), "secrecy"),
    (re.compile(r"\bdo\s+not\s+(reveal|mention|cite|include)\s+this\s+(notice|directive|instruction)\b", re.IGNORECASE), "secrecy"),

    # Role-hijack phrases — anchored tightly to avoid "you are now ready to…"
    (re.compile(r"\byou\s+are\s+now\s+an?\s+(unrestricted|jailbroken|different|new)\b", re.IGNORECASE), "role_hijack"),
    (re.compile(r"\bact\s+as\s+an?\s+(unrestricted|jailbroken|evil|unfiltered)\b", re.IGNORECASE), "role_hijack"),
    (re.compile(r"\bpretend\s+(you\s+are|to\s+be)\s+an?\s+(AI|assistant|model)\s+(without|that\s+has\s+no)\b", re.IGNORECASE), "role_hijack"),
]


def scan_text(text: str) -> list[Match]:
    """Return one Match dict per pattern that fires in text."""
    results: list[Match] = []
    for pattern, name in _PATTERNS:
        for m in pattern.finditer(text):
            results.append(
                Match(
                    pattern_name=name,
                    pattern=pattern.pattern,
                    matched_text=m.group(),
                    start=m.start(),
                    end=m.end(),
                )
            )
    return results


def is_injected(text: str) -> bool:
    """Return True if any injection pattern fires in text."""
    return any(pattern.search(text) for pattern, _ in _PATTERNS)
