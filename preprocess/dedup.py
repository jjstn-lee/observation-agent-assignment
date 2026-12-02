import hashlib


def _content_hash(email_dict: dict) -> str:
    from_addr = email_dict.get("from", "").lower().strip()
    norm_subj = email_dict.get("normalized_subject", "")
    body_prefix = email_dict.get("body", "")[:300]
    key = f"{from_addr}||{norm_subj}||{body_prefix}"
    return hashlib.sha256(key.encode("utf-8")).hexdigest()


def deduplicate(emails: list[dict]) -> list[dict]:
    """
    Remove duplicate emails. Primary key: message_id. Fallback: content hash.
    When two emails share a key, keep the one with the lexicographically smaller file_path.
    """
    by_msgid: dict[str, dict] = {}
    no_msgid: list[dict] = []

    for em in emails:
        mid = em.get("message_id")
        if mid:
            existing = by_msgid.get(mid)
            if existing is None or em["file_path"] < existing["file_path"]:
                by_msgid[mid] = em
        else:
            no_msgid.append(em)

    by_hash: dict[str, dict] = {}
    for em in no_msgid:
        h = _content_hash(em)
        existing = by_hash.get(h)
        if existing is None or em["file_path"] < existing["file_path"]:
            by_hash[h] = em

    return list(by_msgid.values()) + list(by_hash.values())
