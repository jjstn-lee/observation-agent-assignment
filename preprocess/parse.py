import email
import email.policy
import email.utils
import os
from datetime import datetime, timezone
from pathlib import Path

try:
    from dateutil import parser as dateutil_parser
    _HAS_DATEUTIL = True
except ImportError:
    _HAS_DATEUTIL = False


def _extract_body(msg) -> str:
    if msg.is_multipart():
        parts = []
        for part in msg.walk():
            if part.get_content_type() == "text/plain":
                payload = part.get_payload(decode=True)
                if payload:
                    charset = part.get_content_charset() or "utf-8"
                    try:
                        parts.append(payload.decode(charset, errors="replace"))
                    except LookupError:
                        parts.append(payload.decode("utf-8", errors="replace"))
        return "\n".join(parts).strip()
    else:
        payload = msg.get_payload(decode=True)
        if payload is None:
            raw = msg.get_payload()
            return str(raw).strip() if raw else ""
        charset = msg.get_content_charset() or "utf-8"
        try:
            return payload.decode(charset, errors="replace").strip()
        except LookupError:
            return payload.decode("utf-8", errors="replace").strip()


def _parse_date(date_str: str | None, file_path: str) -> tuple[str | None, str | None]:
    """Return (iso_date_str, date_source). date_source: 'header' | 'mtime' | None."""
    if date_str:
        try:
            dt = email.utils.parsedate_to_datetime(date_str)
            return dt.isoformat(), "header"
        except Exception:
            pass
        if _HAS_DATEUTIL:
            try:
                dt = dateutil_parser.parse(date_str, fuzzy=True)
                if dt.tzinfo is None:
                    dt = dt.replace(tzinfo=timezone.utc)
                return dt.isoformat(), "header"
            except Exception:
                pass

    try:
        mtime = os.path.getmtime(file_path)
        dt = datetime.fromtimestamp(mtime, tz=timezone.utc)
        return dt.isoformat(), "mtime"
    except Exception:
        pass

    return None, None


def _parse_addresses(header_val: str | None) -> list[str]:
    if not header_val:
        return []
    addrs = []
    for name, addr in email.utils.getaddresses([header_val]):
        if addr:
            addrs.append(addr.lower().strip())
    return addrs


def parse_email(file_path: str, repo_root: str) -> dict:
    """Parse a single raw email file. Returns a dict with all extracted fields."""
    abs_path = os.path.abspath(file_path)
    rel_path = os.path.relpath(abs_path, repo_root)

    with open(abs_path, "r", encoding="utf-8", errors="replace") as f:
        msg = email.message_from_file(f, policy=email.policy.compat32)

    body = _extract_body(msg)
    quote_depth = body.count("-----Original Message-----")

    date_str, date_source = _parse_date(msg.get("Date"), abs_path)

    return {
        "file_path": rel_path,
        "message_id": (msg.get("Message-ID") or "").strip().strip("<>").lower() or None,
        "date": date_str,
        "date_source": date_source,
        "from": (msg.get("From") or "").strip(),
        "to": _parse_addresses(msg.get("To")),
        "cc": _parse_addresses(msg.get("Cc")),
        "subject": (msg.get("Subject") or "").strip(),
        "quote_depth": quote_depth,
        "body": body,
        "is_latest_in_thread": False,
    }
