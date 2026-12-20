"""Fetch the public GitHub language data for the portfolio.

[INPUT]: The published README selects projects. GitHub supplies public Linguist maps or a saved profile snapshot.
[OUTPUT]: fetch_languages returns repository bytes, rounded shares and the original UTC fetch timestamp.
[POS]: The language endpoint shares project selection and rounding with the profile artwork workflow.
[PROTOCOL]: Update this header on change, then check AGENTS.md
"""

import re
from datetime import UTC, datetime, timedelta
from threading import Lock
from time import monotonic

import requests

from portfolio.fetch_languages import selected_repositories, summarize

PROFILE = "https://raw.githubusercontent.com/soumyachk101/soumyachk101/main"
README_URL = f"{PROFILE}/README.md"
SNAPSHOT_URL = f"{PROFILE}/data/languages.json"
CACHE_TTL = 300
MAX_AGE = timedelta(days=1)
_cache: tuple[float, dict] | None = None
_lock = Lock()


def _get(session, url):
    response = session.get(url, timeout=3, allow_redirects=False)
    if response.status_code != 200:
        raise ValueError(f"GitHub language source returned HTTP {response.status_code}")
    return response


def _live(session):
    names = selected_repositories(_get(session, README_URL).text)
    records = {}
    for name in names:
        if not re.fullmatch(r"[A-Za-z0-9-]+/(?!\.{1,2}$)[A-Za-z0-9_.-]+", name):
            raise ValueError("Invalid GitHub repository path")
        records[name] = _get(session, f"https://api.github.com/repos/{name}/languages").json()
    return {**summarize(records), "fetched": datetime.now(UTC).isoformat(timespec="seconds")}


def _saved(session):
    saved = _get(session, SNAPSHOT_URL).json()
    if not isinstance(saved, dict) or not isinstance(saved.get("repositories"), dict) or saved.get("pinned"):
        raise ValueError("Invalid language snapshot")
    return {**summarize(saved["repositories"]), "fetched": saved["fetched"]}


def _fallback(session):
    candidates = [_cache[1]] if _cache else []
    try:
        candidates.append(_saved(session))
    except (requests.RequestException, KeyError, ValueError, TypeError):
        pass

    # Repeated fetch failures must never restart the lifetime of an old measurement.
    now = datetime.now(UTC)
    latest = now - MAX_AGE
    chosen = None
    for snapshot in candidates:
        try:
            date = datetime.fromisoformat(snapshot["fetched"])
            if latest < date <= now:
                latest, chosen = date, snapshot
        except (ValueError, TypeError, OverflowError):
            continue
    if chosen is None:
        raise ValueError("GitHub language data unavailable and no recent snapshot")
    return chosen


def fetch_languages() -> dict:
    """Fetch a complete set of anonymous language maps once per warm instance and TTL."""
    global _cache
    with _lock:
        if _cache and monotonic() < _cache[0]:
            return _cache[1]
        with requests.Session() as session:
            # Guest access only, including on machines that have GitHub credentials in .netrc.
            session.trust_env = False
            try:
                snapshot = _live(session)
            except (requests.RequestException, ValueError):
                snapshot = _fallback(session)
        age = datetime.now(UTC) - datetime.fromisoformat(snapshot["fetched"])
        ttl = min(CACHE_TTL, (MAX_AGE - age).total_seconds())
        _cache = (monotonic() + ttl, snapshot)
        return snapshot
