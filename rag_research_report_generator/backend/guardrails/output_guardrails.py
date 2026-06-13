"""
FIX: Threshold lowered 60% → 50% (AI paraphrases don't match verbatim).
FIX: Single-digit numbers excluded (they appear everywhere, inflate score).
"""

import re

def _extract_key_phrases(text: str, max_phrases: int = 50) -> set:
    phrases: set = set()

    numbers = re.findall(r'\b\d+(?:[.,]\d+)?%?\b', text)
    phrases.update(n for n in numbers if len(n) >= 2)   # skip single digits

    quoted = re.findall(r'"([^"]{4,60})"', text)
    phrases.update(q.lower() for q in quoted)

    proper = re.findall(r'\b[A-Z][a-z]+(?:\s+[A-Z][a-z]+)+\b', text)
    phrases.update(p.lower() for p in proper)

    return set(list(phrases)[:max_phrases])


def verify_output(report: str, chunks: list) -> tuple:
    THRESHOLD = 0.50

    if not chunks:
        return True, []

    combined_context = " ".join(chunks).lower()
    report_phrases = _extract_key_phrases(report)

    if not report_phrases:
        return True, []

    unverified = [
        phrase for phrase in report_phrases
        if len(phrase) >= 3 and phrase not in combined_context
    ]

    verification_rate = 1.0 - (len(unverified) / max(len(report_phrases), 1))
    is_verified = verification_rate >= THRESHOLD

    return is_verified, unverified