import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent.parent))
from preprocess.preprocess import slim_thread, _KEEP_EMAIL_FIELDS, _MAX_BODY_CHARS


def _thread(emails, email_count=None):
    return {
        "thread_id": "aabbccdd",
        "normalized_subject": "test subject",
        "email_count": email_count if email_count is not None else len(emails),
        "emails": emails,
    }


def _email(**kwargs):
    base = {"file_path": "corpus/x", "from": "a@b.com", "to": "c@d.com", "body": "hello"}
    base.update(kwargs)
    return base


def test_slim_keeps_only_latest():
    emails = [
        _email(body="old", is_latest_in_thread=False),
        _email(body="new", is_latest_in_thread=True),
    ]
    result = slim_thread(_thread(emails))
    assert len(result["emails"]) == 1
    assert result["emails"][0]["body"] == "new"


def test_slim_drops_extra_fields():
    email = _email(is_latest_in_thread=True, subject="should be dropped", date="2001-01-01")
    result = slim_thread(_thread([email]))
    output_fields = set(result["emails"][0].keys())
    assert output_fields <= _KEEP_EMAIL_FIELDS
    assert "subject" not in output_fields
    assert "date" not in output_fields


def test_slim_keeps_required_fields():
    email = _email(is_latest_in_thread=True)
    result = slim_thread(_thread([email]))
    for field in ("file_path", "from", "to", "body"):
        assert field in result["emails"][0]


def test_slim_truncates_long_body():
    long_body = "x" * (_MAX_BODY_CHARS + 500)
    email = _email(body=long_body, is_latest_in_thread=True)
    result = slim_thread(_thread([email]))
    out_body = result["emails"][0]["body"]
    assert len(out_body) < len(long_body)
    assert "truncated" in out_body
    assert "500 chars omitted" in out_body


def test_slim_short_body_untouched():
    short_body = "x" * 100
    email = _email(body=short_body, is_latest_in_thread=True)
    result = slim_thread(_thread([email]))
    assert result["emails"][0]["body"] == short_body


def test_slim_preserves_email_count():
    emails = [_email(is_latest_in_thread=True)]
    result = slim_thread(_thread(emails, email_count=42))
    assert result["email_count"] == 42


def test_slim_preserves_thread_metadata():
    emails = [_email(is_latest_in_thread=True)]
    result = slim_thread(_thread(emails))
    assert result["thread_id"] == "aabbccdd"
    assert result["normalized_subject"] == "test subject"
