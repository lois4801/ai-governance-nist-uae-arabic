"""Bilingual Arabic (ar) and English (en) routing, PII redaction, and grounding checks."""

from __future__ import annotations

import re
import unicodedata

from .schemas import RedactionFinding

ARABIC_INDIC = str.maketrans("٠١٢٣٤٥٦٧٨٩۰۱۲۳۴۵۶۷۸۹", "01234567890123456789")
ARABIC_LETTER_RE = re.compile(r"[\u0600-\u06FF\u0750-\u077F\u08A0-\u08FF]")
LATIN_LETTER_RE = re.compile(r"[A-Za-z]")
ARABIC_DIACRITICS_RE = re.compile(r"[\u064B-\u065F\u0670\u0640]")

EMAIL_RE = re.compile(r"\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}\b")
EMIRATES_ID_RE = re.compile(r"(?<!\d)784[-\s]?\d{4}[-\s]?\d{7}[-\s]?\d(?!\d)")
IBAN_RE = re.compile(r"\b[A-Z]{2}\d{2}(?:\s?[A-Z0-9]{4}){3,8}(?:\s?[A-Z0-9]{1,4})?\b")
UAE_PHONE_RE = re.compile(
    r"(?<![\d+])(?:\+971|00971|971)[\s.-]?\(?0?\)?[\s.-]?[2-9](?:[\s.-]?\d){7,8}(?!\d)"
    r"|(?<!\d)0(?:5[024568]|[2-4679])[\s.-]?\d{3}[\s.-]?\d{4}(?!\d)"
)
CANADA_PHONE_RE = re.compile(
    r"(?<![\d+])(?:\+?1[\s.-]?)?\(?[2-9]\d{2}\)?[\s.-]?[2-9]\d{2}[\s.-]?\d{4}(?!\d)"
)

PLACEHOLDERS = {
    "email": "[EMAIL_REDACTED]",
    "emirates_id": "[EMIRATES_ID_REDACTED]",
    "iban": "[IBAN_REDACTED]",
    "uae_phone": "[UAE_PHONE_REDACTED]",
    "canada_phone": "[CANADA_PHONE_REDACTED]",
}

EN_STOPWORDS = frozenset(
    "a an the and or but if of to in on at by for with from is are was were be been being this that these those "
    "it its as into than then so such can could should would will may might must not no yes do does did have has had "
    "you your we our they their he she his her i me my".split()
)
AR_STOPWORDS = frozenset(
    "في من على الى إلى عن مع هذا هذه ذلك التي الذي و او أو ثم هو هي هم ان أن إن كان كانت لا ما هل كل بين عند لدى قد لم لن".split()
)


def normalize_digits(text: str) -> str:
    """Convert Arabic-Indic and Eastern Arabic-Indic digits to ASCII digits."""
    return text.translate(ARABIC_INDIC)


def detect_language(text: str) -> dict:
    """Route text to Arabic (ar), English (en), mixed, or unknown."""
    arabic = len(ARABIC_LETTER_RE.findall(text))
    latin = len(LATIN_LETTER_RE.findall(text))
    total = arabic + latin
    if total == 0:
        route = "unknown"
    else:
        share = arabic / total
        if share >= 0.85:
            route = "ar"
        elif share <= 0.15:
            route = "en"
        else:
            route = "mixed"
    return {
        "route": route,
        "direction": "rtl" if route in ("ar", "mixed") else "ltr",
        "arabic_letters": arabic,
        "latin_letters": latin,
        "arabic_share": round(arabic / total, 4) if total else 0.0,
    }


def iban_is_valid(candidate: str) -> bool:
    """Validate an International Bank Account Number (IBAN) with the ISO 13616 mod-97 check."""
    compact = re.sub(r"\s+", "", candidate).upper()
    if not re.fullmatch(r"[A-Z]{2}\d{2}[A-Z0-9]{11,30}", compact):
        return False
    rearranged = compact[4:] + compact[:4]
    numeric = "".join(str(int(ch, 36)) for ch in rearranged)
    return int(numeric) % 97 == 1


def _mask(value: str) -> str:
    compact = re.sub(r"\s+", "", value)
    return "*" * max(len(compact) - 4, 0) + compact[-4:]


def redact_pii(text: str) -> dict:
    """Redact emails, Emirates IDs, IBANs, and UAE / Canadian phone numbers."""
    working = normalize_digits(text)
    findings: list[RedactionFinding] = []
    spans: list[tuple[int, int, str]] = []

    def overlaps(start: int, end: int) -> bool:
        return any(start < e and end > s for s, e, _ in spans)

    def collect(pattern: re.Pattern[str], kind: str, validator=None) -> None:
        for match in pattern.finditer(working):
            start, end = match.span()
            if overlaps(start, end):
                continue
            if validator and not validator(match.group(0)):
                continue
            spans.append((start, end, kind))
            findings.append(RedactionFinding(kind=kind, masked=_mask(match.group(0)), start=start, end=end))

    collect(EMAIL_RE, "email")
    collect(EMIRATES_ID_RE, "emirates_id")
    collect(IBAN_RE, "iban", iban_is_valid)
    collect(UAE_PHONE_RE, "uae_phone")
    collect(CANADA_PHONE_RE, "canada_phone")

    redacted = working
    for start, end, kind in sorted(spans, key=lambda s: s[0], reverse=True):
        redacted = redacted[:start] + PLACEHOLDERS[kind] + redacted[end:]

    counts: dict[str, int] = {}
    for f in findings:
        counts[f.kind] = counts.get(f.kind, 0) + 1
    return {
        "redacted_text": redacted,
        "language": detect_language(text)["route"],
        "finding_count": len(findings),
        "counts_by_kind": counts,
        "findings": [
            {"kind": f.kind, "masked": f.masked, "start": f.start, "end": f.end}
            for f in sorted(findings, key=lambda f: f.start)
        ],
    }


def _normalize_arabic(token: str) -> str:
    token = ARABIC_DIACRITICS_RE.sub("", token)
    token = token.replace("أ", "ا").replace("إ", "ا").replace("آ", "ا").replace("ة", "ه").replace("ى", "ي")
    return token


def content_tokens(text: str) -> set[str]:
    """Extract meaningful English and Arabic tokens for grounding comparison."""
    cleaned = normalize_digits(text).lower()
    raw = re.findall(r"[a-z0-9]+|[\u0600-\u06FF]+", cleaned)
    tokens = set()
    for tok in raw:
        tok = _normalize_arabic(tok)
        if tok in EN_STOPWORDS or tok in AR_STOPWORDS:
            continue
        if len(tok) < 2 and not tok.isdigit():
            continue
        tokens.add(tok)
    return tokens


def split_sentences(text: str) -> list[str]:
    parts = re.split(r"(?<=[.!?؟])\s+|\n+", text.strip())
    return [p.strip() for p in parts if p.strip()]


def verify_grounding(answer: str, sources: list[str], threshold: float = 0.6) -> dict:
    """Deterministically check that each answer sentence is supported by the sources."""
    source_tokens: set[str] = set()
    for src in sources:
        source_tokens |= content_tokens(src)
    sentences = []
    supported = 0
    for sentence in split_sentences(answer):
        tokens = content_tokens(sentence)
        if not tokens:
            continue
        overlap = tokens & source_tokens
        score = round(len(overlap) / len(tokens), 4)
        numbers = {t for t in tokens if any(ch.isdigit() for ch in t)}
        missing_numbers = sorted(numbers - source_tokens)
        ok = score >= threshold and not missing_numbers
        supported += int(ok)
        sentences.append({
            "sentence": sentence,
            "support_score": score,
            "grounded": ok,
            "unsupported_terms": sorted(tokens - source_tokens),
            "unsupported_numbers": missing_numbers,
        })
    total = len(sentences)
    return {
        "grounded": total > 0 and supported == total,
        "sentences_checked": total,
        "sentences_grounded": supported,
        "grounded_ratio": round(supported / total, 4) if total else 0.0,
        "threshold": threshold,
        "details": sentences,
    }


def strip_marks(text: str) -> str:
    """Remove Unicode combining marks (helper for callers comparing Arabic text)."""
    return "".join(ch for ch in unicodedata.normalize("NFKD", text) if not unicodedata.combining(ch))
