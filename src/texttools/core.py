"""Core text processing utilities — stdlib only, zero dependencies."""

from __future__ import annotations

import hashlib
import json
import re
import unicodedata


def slugify(text: str) -> str:
    """Convert text to a URL-safe slug.

    Normalizes unicode, lowercases, replaces non-alphanumeric characters
    with hyphens, and collapses consecutive hyphens.
    """
    text = unicodedata.normalize("NFKD", text)
    text = text.encode("ascii", "ignore").decode("ascii")
    text = text.lower()
    # Remove apostrophes before slugifying
    text = text.replace("'", "")
    text = re.sub(r"[^a-z0-9]+", "-", text)
    text = text.strip("-")
    return re.sub(r"-{2,}", "-", text)


def truncate(text: str, max_len: int = 100, suffix: str = "...") -> str:
    """Smart truncation at word boundary.

    If the text fits within max_len (including suffix), it is returned
    unchanged.  Otherwise, text is cut at the last word boundary that
    still allows the suffix to fit.
    """
    if len(text) <= max_len:
        return text
    if len(suffix) >= max_len:
        return suffix[:max_len]
    available = max_len - len(suffix)
    truncated = text[:available]
    # Try to cut at the last space so we don't split a word
    last_space = truncated.rfind(" ")
    if last_space > 0:
        truncated = truncated[:last_space]
    return truncated + suffix


def strip_html(text: str) -> str:
    """Remove all HTML tags from *text*."""
    return re.sub(r"<[^>]+>", "", text)


def word_count(text: str) -> int:
    """Return the number of words in *text*."""
    words = text.split()
    return len(words)


def reading_time(text: str, wpm: int = 200) -> int:
    """Estimated reading time in minutes based on *wpm* (default 200)."""
    words = word_count(text)
    minutes = words / wpm
    return max(1, round(minutes)) if words > 0 else 0


_EMAIL_RE = re.compile(
    r"[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{1,}"
)


def extract_emails(text: str) -> list[str]:
    """Find all email addresses in *text*."""
    return _EMAIL_RE.findall(text)


_URL_RE = re.compile(
    r"https?://[^\s<>()\"']+|[a-zA-Z0-9-]+\.[a-zA-Z]{2,}[^\s<>()\"']*[a-zA-Z0-9/]"
)


def extract_urls(text: str) -> list[str]:
    """Find all URLs in *text*."""
    return _URL_RE.findall(text)


def mask_sensitive(text: str, mask_char: str = "*") -> str:
    """Mask emails, phone numbers, and SSNs in *text*.

    Email: show first char of local part, mask the rest before @.
    Phone: mask all but last 4 digits (supports various formats).
    SSN (XXX-XX-XXXX): mask all but last 4 digits.
    """
    # Mask emails: show first char of local part (masked if only 1 char)
    def _mask_email(m: re.Match) -> str:
        local = m.group(0).split("@")[0]
        domain = m.group(0).split("@")[1]
        if len(local) <= 1:
            return mask_char + "@" + domain
        return local[0] + mask_char * (len(local) - 1) + "@" + domain

    text = re.sub(r"[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{1,}", _mask_email, text)

    # Mask SSNs (XXX-XX-XXXX format)
    text = re.sub(
        r"\b\d{3}-\d{2}-(\d{4})\b",
        lambda m: mask_char * 3 + "-" + mask_char * 2 + "-" + m.group(1),
        text,
    )

    # Mask phone numbers (various formats, at least 7 digits)
    def _mask_phone(m: re.Match) -> str:
        digits = re.sub(r"\D", "", m.group(0))
        visible = digits[-4:]
        masked_count = len(digits) - 4
        return mask_char * masked_count + visible

    text = re.sub(
        r"(?<!\w)(?:\+?1[-.\s]?)?\(?\d{3}\)?[-.\s]?\d{3}[-.\s]?\d{4}(?!\w)",
        _mask_phone,
        text,
    )

    return text


def table_format(
    headers: list[str],
    rows: list[list[str]],
    padding: int = 2,
) -> str:
    """Format *headers* and *rows* as an aligned text table.

    Columns are auto-sized to fit the widest cell.
    """
    if not headers:
        return ""
    # Build column widths
    col_count = len(headers)
    col_widths = [len(h) for h in headers]
    for row in rows:
        for i, cell in enumerate(row):
            if i < col_count:
                col_widths[i] = max(col_widths[i], len(str(cell)))

    pad = " " * padding
    lines: list[str] = []

    def _fmt_row(cells: list[str]) -> str:
        parts = []
        for i, cell in enumerate(cells):
            parts.append(str(cell).ljust(col_widths[i]) if i < col_count else str(cell))
        return pad + pad.join(parts) + pad

    lines.append(_fmt_row(headers))

    separator = pad + pad.join("-" * w for w in col_widths) + pad
    lines.append(separator)

    for row in rows:
        lines.append(_fmt_row(row))

    return "\n".join(lines)


def json_safe(text: str) -> str:
    """Make *text* JSON-safe by escaping control characters.

    Uses json.dumps to handle all necessary escaping.
    """
    return json.dumps(text)[1:-1]  # strip surrounding quotes


def normalize_whitespace(text: str) -> str:
    """Collapse multiple whitespace characters into single spaces and strip."""
    return re.sub(r"\s+", " ", text).strip()


def camel_to_snake(text: str) -> str:
    """Convert CamelCase or camelCase to snake_case."""
    # Handle consecutive uppercase as a group (e.g., HTML5 → html5)
    s = re.sub(r"(.)([A-Z][a-z]+)", r"\1_\2", text)
    s = re.sub(r"([a-z0-9])([A-Z])", r"\1_\2", s)
    return s.lower().strip("_")


def snake_to_camel(text: str) -> str:
    """Convert snake_case to CamelCase (PascalCase)."""
    return "".join(word.capitalize() for word in text.split("_") if word)


def count_syllables(text: str) -> int:
    """Estimate syllable count for reading level analysis.

    Uses a vowel-group heuristic: count groups of consecutive vowels
    in each word, minus common silent-e endings, with a minimum of 1.
    """
    words = text.lower().split()
    total = 0
    for word in words:
        word = re.sub(r"[^a-z]", "", word)
        if not word:
            continue
        # Count vowel groups
        vowel_groups = re.findall(r"[aeiouy]+", word)
        count = len(vowel_groups)
        # Subtract silent e
        if word.endswith("e") and count > 1:
            count -= 1
        # Subtract -le at end
        if word.endswith("le") and len(word) > 2 and word[-3] not in "aeiouy":
            pass  # -le counts as a syllable, keep it
        total += max(1, count)
    return total


def fingerprint(text: str) -> str:
    """Create a fuzzy hash for near-duplicate detection.

    Normalizes whitespace, lowercases, sorts words, then hashes.
    Useful for detecting paraphrased or reformatted duplicates.
    """
    words = normalize_whitespace(text).lower().split()
    words.sort()
    normalized = " ".join(words)
    return hashlib.sha256(normalized.encode("utf-8")).hexdigest()
