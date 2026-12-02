import hashlib
import re

_PREFIX = re.compile(r"^(re|fw|fwd)\s*:\s*", re.IGNORECASE)


def normalize_subject(s: str) -> str:
    s = s.strip()
    if not s:
        return "(no subject)"
    while True:
        new = _PREFIX.sub("", s).strip()
        if not new:
            return "(no subject)"
        if new == s:
            return s.lower()
        s = new


def thread_id(normalized_subject: str) -> str:
    return hashlib.sha256(normalized_subject.encode("utf-8")).hexdigest()[:8]


def group_into_threads(emails: list[dict]) -> list[dict]:
    """
    Attach normalized_subject to each email, group by it, detect latest per thread.
    Returns list of thread dicts sorted by email_count descending.
    """
    for em in emails:
        em["normalized_subject"] = normalize_subject(em.get("subject", ""))

    groups: dict[str, list[dict]] = {}
    for em in emails:
        ns = em["normalized_subject"]
        groups.setdefault(ns, []).append(em)

    threads = []
    for ns, members in groups.items():
        def sort_key(e):
            d = e.get("date")
            return (d or "", e.get("quote_depth", 0))

        members.sort(key=sort_key, reverse=True)
        members[0]["is_latest_in_thread"] = True
        for em in members[1:]:
            em["is_latest_in_thread"] = False

        threads.append({
            "thread_id": thread_id(ns),
            "normalized_subject": ns,
            "email_count": len(members),
            "emails": members,
        })

    threads.sort(key=lambda t: (-t["email_count"], t["normalized_subject"]))
    return threads
