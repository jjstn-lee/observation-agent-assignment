from preprocess.dedup import deduplicate


def _make(file_path, message_id=None, subject="topic", from_="a@a.com", body="hello"):
    return {
        "file_path": file_path,
        "message_id": message_id,
        "normalized_subject": subject,
        "from": from_,
        "body": body,
    }


def test_same_message_id_keeps_smaller_path():
    emails = [
        _make("corpus/b/2.", message_id="abc123"),
        _make("corpus/a/1.", message_id="abc123"),
    ]
    result = deduplicate(emails)
    assert len(result) == 1
    assert result[0]["file_path"] == "corpus/a/1."


def test_different_message_ids_both_survive():
    emails = [
        _make("corpus/a/1.", message_id="id1"),
        _make("corpus/b/2.", message_id="id2"),
    ]
    result = deduplicate(emails)
    assert len(result) == 2


def test_no_message_id_content_hash_dedup():
    emails = [
        _make("corpus/b/2.", message_id=None, body="same body content"),
        _make("corpus/a/1.", message_id=None, body="same body content"),
    ]
    result = deduplicate(emails)
    assert len(result) == 1
    assert result[0]["file_path"] == "corpus/a/1."


def test_no_message_id_different_body_both_survive():
    emails = [
        _make("corpus/a/1.", message_id=None, body="body one"),
        _make("corpus/b/2.", message_id=None, body="body two"),
    ]
    result = deduplicate(emails)
    assert len(result) == 2


def test_mixed_id_and_no_id():
    emails = [
        _make("corpus/a/1.", message_id="id1"),
        _make("corpus/b/2.", message_id=None, body="unique"),
    ]
    result = deduplicate(emails)
    assert len(result) == 2
