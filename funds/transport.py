"""Bounded transport; callers must approve source access before invoking."""
import hashlib
import time
from datetime import datetime, timezone
from urllib.request import Request, urlopen
from urllib.error import HTTPError, URLError

def fetch(url, *, approved=False, opener=urlopen, sleep=time.sleep):
    if not approved or not url.startswith("https://"):
        raise ValueError("source not approved")
    attempts = []
    for i in range(3):
        try:
            with opener(Request(url, headers={"User-Agent": "fund-analysis/0.1"}), timeout=15) as response:
                if response.geturl() != url:
                    raise ValueError("unexpected redirect")
                body = response.read(2_000_001)
                if not body or len(body) > 2_000_000:
                    raise ValueError("invalid body size")
                attempts.append({"status": response.status, "at": datetime.now(timezone.utc).isoformat()})
                return body, {"url": url, "attempts": attempts, "sha256": hashlib.sha256(body).hexdigest()}
        except (HTTPError, URLError, TimeoutError) as exc:
            status = getattr(exc, "code", None)
            attempts.append({"status": status, "error": type(exc).__name__, "at": datetime.now(timezone.utc).isoformat()})
            if i == 2 or (status is not None and status not in {500, 502, 503, 504}):
                break
            sleep(2 ** i)
    return None, {"url": url, "attempts": attempts, "sha256": None}
