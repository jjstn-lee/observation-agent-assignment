import os
import tempfile
from preprocess.parse import parse_email


RAW_EMAIL_VALID_DATE = """\
Message-ID: <test123@example.com>
Date: Fri, 14 Dec 2001 08:11:23 -0800 (PST)
From: alice@example.com
To: bob@example.com
Subject: RE: Test Subject
Mime-Version: 1.0
Content-Type: text/plain; charset=us-ascii

Hello Bob.

-----Original Message-----
From: Bob
Subject: Test Subject

Hi Alice.
"""

RAW_EMAIL_NO_DATE = """\
Message-ID: <nodate@example.com>
From: alice@example.com
To: bob@example.com
Subject: No Date Email
Content-Type: text/plain; charset=us-ascii

Body text here.
"""

RAW_EMAIL_MALFORMED_DATE = """\
Message-ID: <baddate@example.com>
Date: not a real date at all
From: alice@example.com
Subject: Malformed Date
Content-Type: text/plain; charset=us-ascii

Body.
"""


def _write_temp(content: str):
    f = tempfile.NamedTemporaryFile(mode="w", suffix=".email", delete=False, encoding="utf-8")
    f.write(content)
    f.close()
    return f.name


def test_valid_date_source_is_header():
    path = _write_temp(RAW_EMAIL_VALID_DATE)
    try:
        result = parse_email(path, os.path.dirname(path))
        assert result["date_source"] == "header"
        assert "2001-12-14" in result["date"]
    finally:
        os.unlink(path)


def test_no_date_falls_back_to_mtime():
    path = _write_temp(RAW_EMAIL_NO_DATE)
    try:
        result = parse_email(path, os.path.dirname(path))
        assert result["date_source"] == "mtime"
        assert result["date"] is not None
    finally:
        os.unlink(path)


def test_quote_depth_counted():
    path = _write_temp(RAW_EMAIL_VALID_DATE)
    try:
        result = parse_email(path, os.path.dirname(path))
        assert result["quote_depth"] == 1
    finally:
        os.unlink(path)


def test_message_id_stripped_of_brackets():
    path = _write_temp(RAW_EMAIL_VALID_DATE)
    try:
        result = parse_email(path, os.path.dirname(path))
        assert result["message_id"] == "test123@example.com"
    finally:
        os.unlink(path)


def test_body_contains_text():
    path = _write_temp(RAW_EMAIL_VALID_DATE)
    try:
        result = parse_email(path, os.path.dirname(path))
        assert "Hello Bob" in result["body"]
    finally:
        os.unlink(path)


def test_malformed_date_falls_back():
    path = _write_temp(RAW_EMAIL_MALFORMED_DATE)
    try:
        result = parse_email(path, os.path.dirname(path))
        # Should fall through to mtime since the header is unparseable
        assert result["date"] is not None
    finally:
        os.unlink(path)
