"""Load only official LeetCode badge art and make it safe for standalone SVG embeds.

[INPUT]: Public badge records containing CDN URLs or LeetCode-relative static paths.
[OUTPUT]: A URL-to-PNG map; absent or unavailable artwork is deliberately omitted.
[POS]: Called by the badge route and can also be used for local previews.
[PROTOCOL]: Update this header on change, then check AGENTS.md.
"""

import base64
from concurrent.futures import ThreadPoolExecutor
from functools import lru_cache
import io
import re
import time
from urllib.parse import urljoin, urlsplit

from PIL import Image
import requests

from profile_badge_art_cache import PNG_BY_SOURCE


ALLOWED_PATHS = {
    "leetcode.com": ("/static/images/badges/", "/static_assets/"),
    "assets.leetcode.com": ("/static_assets/", "/static/images/badges/"),
}
MAX_BYTES = 2 * 1024 * 1024
MAX_SIDE = 2048
TARGET = 192
TIMEOUT = 5
_HEADERS = {
    "User-Agent": "soumya-leetcode-api/1.0",
    "Referer": "https://leetcode.com/",
    "Accept": "image/png,image/webp,image/gif",
}
_ART_PATH = re.compile(r"/[a-zA-Z0-9_./-]+\.(png|webp|gif)\Z", re.IGNORECASE)


def official_icon_url(raw: object, parent: str = "https://leetcode.com/") -> str | None:
    if not isinstance(raw, str) or not raw or raw.startswith("//") or any(
        c.isspace() or ord(c) < 32 or c == "\\" for c in raw
    ):
        return None
    try:
        parsed = urlsplit(urljoin(parent, raw))
        host = parsed.hostname
        if (parsed.scheme != "https" or host not in ALLOWED_PATHS or parsed.username is not None
                or parsed.password is not None or parsed.port not in (None, 443) or parsed.fragment):
            return None
        if not (_ART_PATH.fullmatch(parsed.path) and
                any(parsed.path.startswith(prefix) for prefix in ALLOWED_PATHS[host])):
            return None
        if ".." in parsed.path.split("/") or "//" in parsed.path:
            return None
    except ValueError:
        return None
    return parsed.geturl()


def _compact_png(raw: bytes) -> str:
    with Image.open(io.BytesIO(raw), formats=("PNG", "WEBP", "GIF")) as source:
        w, h = source.size
        if not w or not h or max(w, h) > MAX_SIDE:
            raise ValueError("Unexpected official artwork dimensions")
        art = source.convert("RGBA")
    bounds = art.getchannel("A").getbbox()
    if bounds is None:
        raise ValueError("Blank badge artwork")
    # Remove unused transparent margins, never crop or redraw the visible official artwork.
    art = art.crop(bounds)
    art.thumbnail((TARGET, TARGET), Image.Resampling.LANCZOS)
    output = io.BytesIO()
    art.save(output, "PNG", optimize=True)
    return base64.b64encode(output.getvalue()).decode("ascii")


@lru_cache(maxsize=64)
def _load_official_png(url: str) -> str:
    deadline = time.monotonic() + TIMEOUT
    for _ in range(3):
        remaining = deadline - time.monotonic()
        if remaining <= 0:
            raise TimeoutError("Official artwork timed out")
        with requests.get(url, allow_redirects=False, stream=True, headers=_HEADERS,
                          timeout=(min(2, remaining), min(3, remaining))) as response:
            if response.is_redirect:
                redirected = official_icon_url(response.headers.get("Location"), url)
                if redirected is None or redirected == url:
                    raise ValueError("Out-of-scope badge artwork redirect")
                url = redirected
                continue
            response.raise_for_status()
            if response.status_code != 200:
                raise ValueError("Unexpected badge artwork response")
            if int(response.headers.get("Content-Length", "0")) > MAX_BYTES:
                raise ValueError("Badge artwork exceeds the size limit")
            body = bytearray()
            for chunk in response.iter_content(32 * 1024):
                if time.monotonic() >= deadline:
                    raise TimeoutError("Official artwork timed out")
                if len(body) + len(chunk) > MAX_BYTES:
                    raise ValueError("Badge artwork exceeds the size limit")
                body.extend(chunk)
            return _compact_png(bytes(body))
    raise ValueError("Too many badge artwork redirects")


def fetch_icon_b64(raw: object) -> str:
    url = official_icon_url(raw)
    if not url:
        return ""
    if url in PNG_BY_SOURCE:
        return PNG_BY_SOURCE[url]
    try:
        return _load_official_png(url)
    except (requests.RequestException, ValueError, OSError, Image.DecompressionBombError):
        return ""


def collect_badge_icons(badges: list[dict]) -> dict[str, str]:
    # Assets are public, versioned paths. Reuse decoded images and parallelize cold fetches.
    originals: dict[str, str] = {}
    for badge in badges:
        raw = badge.get("icon")
        url = official_icon_url(raw)
        if url:
            originals[raw] = url
    if not originals:
        return {}
    distinct = list(dict.fromkeys(originals.values()))
    with ThreadPoolExecutor(max_workers=min(8, len(distinct))) as pool:
        loaded = dict(zip(distinct, pool.map(fetch_icon_b64, distinct)))
    return {raw: loaded[url] for raw, url in originals.items() if loaded[url]}
