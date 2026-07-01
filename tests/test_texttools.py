"""Tests for texttools — 40+ test cases covering all functions."""

import sys
import os
import unittest

# Ensure src is importable
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src"))

from texttools.core import (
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


class TestSlugify(unittest.TestCase):
    def test_basic(self):
        self.assertEqual(slugify("Hello World"), "hello-world")

    def test_accented(self):
        self.assertEqual(slugify("Café Résumé"), "cafe-resume")

    def test_apostrophe(self):
        self.assertEqual(slugify("What's up?!"), "whats-up")

    def test_multiple_spaces(self):
        self.assertEqual(slugify("a  b   c"), "a-b-c")

    def test_leading_trailing(self):
        self.assertEqual(slugify("--hello--"), "hello")

    def test_empty(self):
        self.assertEqual(slugify(""), "")

    def test_numbers(self):
        self.assertEqual(slugify("Python 3.11"), "python-3-11")


class TestTruncate(unittest.TestCase):
    def test_short_text(self):
        self.assertEqual(truncate("hi", 10), "hi")

    def test_exact_length(self):
        text = "a" * 100
        self.assertEqual(truncate(text, 100), text)

    def test_over_length(self):
        result = truncate("hello world", 8, suffix="...")
        self.assertTrue(result.endswith("..."))
        self.assertTrue(len(result) <= 8)

    def test_word_boundary(self):
        result = truncate("the quick brown fox", 15, suffix="...")
        self.assertEqual(result, "the quick...")

    def test_no_word_boundary(self):
        result = truncate("abcdefghij", 5, suffix="..")
        self.assertEqual(result, "abc..")

    def test_suffix_longer_than_max(self):
        result = truncate("hello", 2, suffix="...")
        self.assertEqual(result, "..")

    def test_custom_suffix(self):
        result = truncate("hello world", 8, suffix=" [more]")
        self.assertTrue(result.endswith(" [more]"))


class TestStripHtml(unittest.TestCase):
    def test_basic(self):
        self.assertEqual(strip_html("<p>Hello</p>"), "Hello")

    def test_nested(self):
        self.assertEqual(strip_html("<div><b>bold</b> text</div>"), "bold text")

    def test_self_closing(self):
        self.assertEqual(strip_html("line1<br/>line2"), "line1line2")

    def test_empty(self):
        self.assertEqual(strip_html(""), "")

    def test_with_attributes(self):
        self.assertEqual(
            strip_html('<a href="url">link</a>'), "link"
        )


class TestWordCount(unittest.TestCase):
    def test_basic(self):
        self.assertEqual(word_count("hello world"), 2)

    def test_empty(self):
        self.assertEqual(word_count(""), 0)

    def test_multiple_spaces(self):
        self.assertEqual(word_count("a  b   c"), 3)

    def test_single_word(self):
        self.assertEqual(word_count("hello"), 1)

    def test_newlines(self):
        self.assertEqual(word_count("hello\nworld"), 2)


class TestReadingTime(unittest.TestCase):
    def test_empty(self):
        self.assertEqual(reading_time(""), 0)

    def test_short(self):
        # 10 words at 200 wpm = 0.05 min → rounds to 0, but max(1, 0)=1 for nonzero
        self.assertEqual(reading_time("one two three"), 1)

    def test_known(self):
        # 400 words at 200 wpm = 2 min
        text = "word " * 400
        self.assertEqual(reading_time(text, 200), 2)

    def test_custom_wpm(self):
        # 200 words at 100 wpm = 2 min
        text = "word " * 200
        self.assertEqual(reading_time(text, 100), 2)


class TestExtractEmails(unittest.TestCase):
    def test_single(self):
        self.assertEqual(extract_emails("Contact user@example.com"), ["user@example.com"])

    def test_multiple(self):
        emails = extract_emails("a@b.c and x@y.z")
        self.assertEqual(emails, ["a@b.c", "x@y.z"])

    def test_none(self):
        self.assertEqual(extract_emails("no emails here"), [])

    def test_with_dots(self):
        result = extract_emails("first.last@domain.co.uk")
        self.assertEqual(result, ["first.last@domain.co.uk"])

    def test_empty(self):
        self.assertEqual(extract_emails(""), [])


class TestExtractUrls(unittest.TestCase):
    def test_http(self):
        self.assertEqual(
            extract_urls("Visit https://example.com now"), ["https://example.com"]
        )

    def test_multiple(self):
        urls = extract_urls("https://a.com and http://b.com")
        self.assertEqual(len(urls), 2)
        self.assertIn("https://a.com", urls)
        self.assertIn("http://b.com", urls)

    def test_none(self):
        self.assertEqual(extract_urls("no urls"), [])

    def test_empty(self):
        self.assertEqual(extract_urls(""), [])


class TestMaskSensitive(unittest.TestCase):
    def test_email(self):
        self.assertEqual(mask_sensitive("john@example.com"), "j***@example.com")

    def test_phone(self):
        self.assertEqual(mask_sensitive("Call 555-123-4567"), "Call ******4567")

    def test_ssn(self):
        self.assertEqual(mask_sensitive("SSN: 123-45-6789"), "SSN: ***-**-6789")

    def test_custom_char(self):
        result = mask_sensitive("john@example.com", mask_char="#")
        self.assertEqual(result, "j###@example.com")

    def test_multiple_emails(self):
        result = mask_sensitive("a@b.com and c@d.com")
        self.assertNotIn("a@b.com", result)
        self.assertIn("*", result)

    def test_no_sensitive(self):
        self.assertEqual(mask_sensitive("Hello world"), "Hello world")


class TestTableFormat(unittest.TestCase):
    def test_basic(self):
        result = table_format(["Name", "Age"], [["Alice", "30"]])
        lines = result.split("\n")
        self.assertEqual(len(lines), 3)  # header + separator + data

    def test_empty_headers(self):
        self.assertEqual(table_format([], []), "")

    def test_padding(self):
        result = table_format(["A"], [["x"]], padding=4)
        self.assertTrue(result.startswith("    "))

    def test_alignment(self):
        result = table_format(["Col1", "Col2"], [["abc", "defgh"]])
        lines = result.split("\n")
        # All lines should have the same length
        self.assertTrue(len(set(len(l) for l in lines)) == 1)

    def test_multiple_rows(self):
        result = table_format(["X"], [["1"], ["2"], ["3"]])
        self.assertEqual(len(result.split("\n")), 5)


class TestJsonSafe(unittest.TestCase):
    def test_control_chars(self):
        self.assertEqual(json_safe("hello\tworld"), r"hello\tworld")

    def test_quotes(self):
        self.assertEqual(json_safe('say "hi"'), r'say \"hi\"')

    def test_newlines(self):
        self.assertEqual(json_safe("line1\nline2"), r"line1\nline2")

    def test_clean_text(self):
        self.assertEqual(json_safe("abc"), "abc")

    def test_backslash(self):
        self.assertEqual(json_safe("a\\b"), r"a\\b")


class TestNormalizeWhitespace(unittest.TestCase):
    def test_multiple_spaces(self):
        self.assertEqual(normalize_whitespace("a  b   c"), "a b c")

    def test_leading_trailing(self):
        self.assertEqual(normalize_whitespace("  hello  "), "hello")

    def test_newlines(self):
        self.assertEqual(normalize_whitespace("hello\n\nworld"), "hello world")

    def test_tabs(self):
        self.assertEqual(normalize_whitespace("a\t\tb"), "a b")

    def test_empty(self):
        self.assertEqual(normalize_whitespace(""), "")


class TestCamelToSnake(unittest.TestCase):
    def test_pascal(self):
        self.assertEqual(camel_to_snake("HelloWorld"), "hello_world")

    def test_camel(self):
        self.assertEqual(camel_to_snake("helloWorld"), "hello_world")

    def test_single(self):
        self.assertEqual(camel_to_snake("Hello"), "hello")

    def test_consecutive_uppercase(self):
        self.assertEqual(camel_to_snake("HTML5Parser"), "html5_parser")

    def test_empty(self):
        self.assertEqual(camel_to_snake(""), "")


class TestSnakeToCamel(unittest.TestCase):
    def test_basic(self):
        self.assertEqual(snake_to_camel("hello_world"), "HelloWorld")

    def test_single(self):
        self.assertEqual(snake_to_camel("hello"), "Hello")

    def test_multiple(self):
        self.assertEqual(snake_to_camel("my_var_name"), "MyVarName")

    def test_empty(self):
        self.assertEqual(snake_to_camel(""), "")

    def test_double_underscore(self):
        self.assertEqual(snake_to_camel("hello__world"), "HelloWorld")


class TestCountSyllables(unittest.TestCase):
    def test_basic(self):
        self.assertGreater(count_syllables("hello"), 0)

    def test_empty(self):
        self.assertEqual(count_syllables(""), 0)

    def test_longer(self):
        result = count_syllables("the quick brown fox jumps")
        self.assertGreater(result, 0)

    def test_known_word(self):
        # "the" should be 1 syllable minimum
        self.assertEqual(count_syllables("the"), 1)

    def test_silent_e(self):
        # "make" — vowel groups: a, e → 2, minus silent e → 1
        self.assertEqual(count_syllables("make"), 1)


class TestFingerprint(unittest.TestCase):
    def test_identical(self):
        self.assertEqual(
            fingerprint("hello world"), fingerprint("hello world")
        )

    def test_normalized(self):
        self.assertEqual(
            fingerprint("hello   world"), fingerprint("hello world")
        )

    def test_case_insensitive(self):
        self.assertEqual(
            fingerprint("Hello World"), fingerprint("hello world")
        )

    def test_word_order(self):
        self.assertEqual(
            fingerprint("world hello"), fingerprint("hello world")
        )

    def test_different(self):
        self.assertNotEqual(
            fingerprint("hello world"), fingerprint("hello earth")
        )

    def test_empty(self):
        self.assertEqual(fingerprint(""), fingerprint(""))

    def test_sha256_length(self):
        fp = fingerprint("test")
        self.assertEqual(len(fp), 64)


if __name__ == "__main__":
    unittest.main()
