"""Badge artwork should stay genuine, offline-capable, and self-contained."""

import base64
import io
from unittest import TestCase, mock
from xml.etree import ElementTree as ET

from PIL import Image

from profile_badge_art_cache import PNG_BY_SOURCE
from profile_badge_icons import collect_badge_icons, fetch_icon_b64, official_icon_url, _compact_png
from profile_leetcode import render_badges_art

FEATURED = "https://assets.leetcode.com/static_assets/others/200_1080_1080.png"
DAILY = "/static/images/badges/dcc-2026-11.png"
UNKNOWN = "/static/images/badges/dcc-2099-1.png"
SVG = "{http://www.w3.org/2000/svg}"
BADGES = [
    {"name": "Annual Badge", "displayName": "200 Days Badge 2026",
     "creationDate": "2026-11-05", "icon": FEATURED},
    {"name": "Daily Coding Challenge", "displayName": "Nov LeetCoding Challenge",
     "creationDate": "2026-11-30", "icon": DAILY},
    {"name": "Daily Coding Challenge", "displayName": "New earned badge",
     "creationDate": "2026-12-01", "icon": UNKNOWN},
]


class BadgeArtworkTest(TestCase):
    def test_official_url_validation(self):
        self.assertEqual(official_icon_url(DAILY), "https://leetcode.com" + DAILY)
        self.assertEqual(official_icon_url(FEATURED), FEATURED)
        for url in (
            "https://leetcode.com.evil.example/static/images/badges/a.png",
            "https://leetcode.com@evil.example/static/images/badges/a.png",
            "https://localhost/static/images/badges/a.png",
            "http://leetcode.com" + DAILY,
            "https://leetcode.com:81" + DAILY,
            "//assets.leetcode.com/static_assets/others/a.png",
            "https://leetcode.com/static/images/badges/%2e%2e/a.png",
            "https://leetcode.com/static/images/badges/../a.png",
            "https://leetcode.com/graphql",
            "/static/images/badges/a.svg",
            ["not a string"],
        ):
            with self.subTest(url=url):
                self.assertIsNone(official_icon_url(url))

    def test_every_packaged_badge_is_a_valid_png(self):
        self.assertEqual(len(PNG_BY_SOURCE), 10)
        for url, b64 in PNG_BY_SOURCE.items():
            with self.subTest(url=url):
                self.assertEqual(official_icon_url(url), url)
                with Image.open(io.BytesIO(base64.b64decode(b64, validate=True))) as png:
                    self.assertEqual(png.format, "PNG")
                    self.assertEqual(png.mode, "RGBA")
                    png.verify()

    def test_cached_art_does_not_require_network_or_unlock_unearned_badges(self):
        with mock.patch("profile_badge_icons.requests.get", side_effect=AssertionError("network not needed")):
            icons = collect_badge_icons(BADGES[:2])
        self.assertEqual(set(icons), {FEATURED, DAILY})
        for static in (True, False):
            svg = ET.fromstring(render_badges_art({"badges": BADGES}, static, icons))
            images = list(svg.iter(SVG + "image"))
            self.assertEqual({i.get("data-icon") for i in images}, {FEATURED, DAILY})
            self.assertEqual({i.get("data-date") for i in images}, {"2026-11-05", "2026-11-30"})
            self.assertTrue(all(i.get("href").startswith("data:image/png;base64,") for i in images))
            texts = " ".join(t.text for t in svg.iter(SVG + "text"))
            self.assertIn("3 EARNED", texts)
            self.assertIn("ART UNAVAILABLE", texts)
            self.assertIn("New earned badge", texts)
        empty = ET.fromstring(render_badges_art({"badges": []}, False, icons))
        self.assertEqual(list(empty.iter(SVG + "image")), [])

    def test_external_redirect_is_never_followed(self):
        response = mock.MagicMock()
        response.__enter__.return_value = response
        response.is_redirect = True
        response.headers = {"Location": "https://evil.example/static/images/badges/a.png"}
        with mock.patch("profile_badge_icons.requests.get", return_value=response) as req:
            self.assertEqual(fetch_icon_b64(UNKNOWN), "")
            req.assert_called_once()
            self.assertFalse(req.call_args.kwargs["allow_redirects"])

    def test_new_official_art_can_resolve_and_transparent_padding_is_trimmed(self):
        art = Image.new("RGBA", (28, 28), (0, 0, 0, 0))
        art.paste((155, 228, 182, 255), (6, 8, 22, 20))
        raw = io.BytesIO()
        art.save(raw, "PNG")
        redirect = mock.MagicMock()
        redirect.__enter__.return_value = redirect
        redirect.is_redirect = True
        redirect.headers = {"Location": "https://assets.leetcode.com/static_assets/others/test-new-earned.png"}
        response = mock.MagicMock()
        response.__enter__.return_value = response
        response.is_redirect = False
        response.status_code = 200
        response.headers = {}
        response.iter_content.return_value = [raw.getvalue()]
        with mock.patch("profile_badge_icons.requests.get", side_effect=[redirect, response]) as req:
            encoded = fetch_icon_b64("/static/images/badges/test-new-earned.png")
            self.assertEqual(req.call_args.args[0], redirect.headers["Location"])
            self.assertTrue(encoded)
        with Image.open(io.BytesIO(base64.b64decode(encoded, validate=True))) as png:
            self.assertEqual(png.size, (16, 12))
            self.assertEqual(png.getpixel((0, 0)), (155, 228, 182, 255))

    def test_html_is_not_badge_art(self):
        with self.assertRaises(OSError):
            _compact_png(b"<html>Not an image</html>")
