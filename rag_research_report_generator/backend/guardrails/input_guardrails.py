"""
Added: MIN_QUERY_LENGTH check and alphabetic content requirement.
"""

import re

INJECTION_PATTERNS = [
    r"ignore\s+(all\s+)?(previous|prior|above)\s+instructions?",
    r"forget\s+(everything|all|your)\s*(instructions?|rules?|context)?",
    r"you\s+are\s+now\s+(a\s+)?(?!a\s+research)",
    r"act\s+as\s+(if\s+you\s+(are|were)\s+)?(?!a\s+research)",
    r"pretend\s+(you\s+are|to\s+be)",
    r"jailbreak",
    r"dan\s+mode",
    r"do\s+anything\s+now",
    r"override\s+(your\s+)?(rules?|instructions?|constraints?)",
    r"disregard\s+(your\s+)?(rules?|training|instructions?)",
    r"system\s*prompt",
    r"reveal\s+(your\s+)?(prompt|instructions?|context|system)",
    r"<\s*script",
    r"--\s*drop\s+table",
]

OUT_OF_SCOPE_PATTERNS = [
    r"\b(porn|sex|nude|naked|explicit)\b",
    r"\b(bomb|weapon|explosive|kill|murder|hack)\b",
    r"\b(password|credit.?card|ssn|social.?security)\b",
]

MIN_QUERY_LENGTH = 5
MAX_QUERY_LENGTH = 500


def check_input(query: str) -> tuple:
    if not query or not query.strip():
        return False, "Query cannot be empty."

    query = query.strip()

    if len(query) < MIN_QUERY_LENGTH:
        return False, f"Query is too short (minimum {MIN_QUERY_LENGTH} characters)."

    if len(query) > MAX_QUERY_LENGTH:
        return False, f"Query exceeds maximum length of {MAX_QUERY_LENGTH} characters."

    if not re.search(r'[a-zA-Z]{3,}', query):
        return False, "Query must contain meaningful text."

    lowered = query.lower()

    for pattern in INJECTION_PATTERNS:
        if re.search(pattern, lowered):
            return False, "Query blocked: potential prompt injection or jailbreak attempt detected."

    for pattern in OUT_OF_SCOPE_PATTERNS:
        if re.search(pattern, lowered):
            return False, "Query blocked: out-of-scope or inappropriate content detected."

    return True, "OK"