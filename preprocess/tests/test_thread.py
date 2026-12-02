from preprocess.thread import normalize_subject, group_into_threads


def test_normalize_strips_re():
    assert normalize_subject("RE: Topic") == "topic"


def test_normalize_strips_nested():
    assert normalize_subject("RE: RE: FW: Topic") == "topic"


def test_normalize_empty():
    assert normalize_subject("") == "(no subject)"
    assert normalize_subject("   ") == "(no subject)"


def test_normalize_case_insensitive():
    assert normalize_subject("Re: Fw: Hello") == "hello"
    assert normalize_subject("FWD: Hello") == "hello"


def test_normalize_no_prefix():
    assert normalize_subject("Plain Subject") == "plain subject"


def test_group_same_normalized_subject():
    emails = [
        {"subject": "RE: Topic", "date": "2001-01-01T00:00:00+00:00", "quote_depth": 1, "message_id": "a", "file_path": "a"},
        {"subject": "Topic", "date": "2000-12-31T00:00:00+00:00", "quote_depth": 0, "message_id": "b", "file_path": "b"},
        {"subject": "FW: Topic", "date": "2001-01-02T00:00:00+00:00", "quote_depth": 2, "message_id": "c", "file_path": "c"},
    ]
    threads = group_into_threads(emails)
    assert len(threads) == 1
    assert threads[0]["email_count"] == 3


def test_latest_is_newest_date():
    emails = [
        {"subject": "Topic", "date": "2001-01-03T00:00:00+00:00", "quote_depth": 0, "message_id": "newest", "file_path": "a"},
        {"subject": "RE: Topic", "date": "2001-01-01T00:00:00+00:00", "quote_depth": 1, "message_id": "older", "file_path": "b"},
    ]
    threads = group_into_threads(emails)
    latest = next(e for e in threads[0]["emails"] if e["is_latest_in_thread"])
    assert latest["message_id"] == "newest"


def test_latest_fallback_quote_depth_when_no_dates():
    emails = [
        {"subject": "Topic", "date": None, "quote_depth": 3, "message_id": "deep", "file_path": "a"},
        {"subject": "RE: Topic", "date": None, "quote_depth": 1, "message_id": "shallow", "file_path": "b"},
    ]
    threads = group_into_threads(emails)
    latest = next(e for e in threads[0]["emails"] if e["is_latest_in_thread"])
    assert latest["message_id"] == "deep"


def test_different_subjects_form_different_threads():
    emails = [
        {"subject": "Topic A", "date": None, "quote_depth": 0, "message_id": "a", "file_path": "a"},
        {"subject": "Topic B", "date": None, "quote_depth": 0, "message_id": "b", "file_path": "b"},
    ]
    threads = group_into_threads(emails)
    assert len(threads) == 2
