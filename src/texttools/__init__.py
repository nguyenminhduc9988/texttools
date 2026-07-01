"""texttools — Collection of text processing utilities."""

from .core import (
    slugify,
    truncate,
    strip_html,
    word_count,
    reading_time,
    extract_emails,
    extract_urls,
    mask_sensitive,
    table_format,
    json_safe,
    normalize_whitespace,
    camel_to_snake,
    snake_to_camel,
    count_syllables,
    fingerprint,
)

__all__ = [
    "slugify",
    "truncate",
    "strip_html",
    "word_count",
    "reading_time",
    "extract_emails",
    "extract_urls",
    "mask_sensitive",
    "table_format",
    "json_safe",
    "normalize_whitespace",
    "camel_to_snake",
    "snake_to_camel",
    "count_syllables",
    "fingerprint",
]

__version__ = "0.1.0"
