"""Check request-time rendering of the GitHub portfolio pictures.

[INPUT]: The WSGI handler receives simulated snapshots and desktop, mobile and static portfolio routes.
[OUTPUT]: Verify the fixed accounts, moving and static variants, changing values and safe icon fallback.
[POS]: These checks run alongside the separate compatibility tests for the classic routes.
[PROTOCOL]: Update this header on change, then check AGENTS.md
"""

import unittest
from unittest.mock import patch
from xml.etree import ElementTree as ET

from test_telemetry_cards import fixtures

from api import index

SVG = "{http://www.w3.org/2000/svg}"


class PortfolioCards(unittest.TestCase):
    def setUp(self):
        self.github, self.leetcode = fixtures()
        self.gh = self.enterContext(patch.object(index, "fetch_github_contributions", return_value=self.github))
        self.lc = self.enterContext(patch.object(index, "fetch_leetcode", return_value=self.leetcode))
        self.enterContext(patch.object(index, "collect_badge_icons", return_value={}))
        self.enterContext(patch.object(index, "fetch_languages", return_value={
            "percentages": {"Rust": 41, "Swift": 59}
        }))
        self.enterContext(patch("urllib.request.urlopen", side_effect=AssertionError("Unexpected icon request")))

    def request(self, name, static):
        path, query = ("/api/index.py", f"portfolio={name}&static=1") if static else (f"/portfolio/{name}", "")
        capture = {}

        def start(status, headers):
            capture.update(status=status, headers=dict(headers))

        response = b"".join(index.app({"PATH_INFO": path, "QUERY_STRING": query}, start)).decode()
        self.assertEqual(capture["status"], "200 OK")
        self.assertIn("max-age=60", capture["headers"]["Cache-Control"])
        self.assertIn("image/svg+xml", capture["headers"]["Content-Type"])
        self.assertEqual("@keyframes" not in response, static)
        root = ET.fromstring(response)
        self.assertEqual(root.get("width"), "470" if name == "languages-mobile.svg" else "860")
        return root

    def test_every_route_renders_both_variants(self):
        for card, expected in {
            "hero-sc.svg": "12,917", "leetcode-card.svg": "465", "leetcode-streak.svg": "465",
            "leetcode-badges.svg": "200 Days", "streak-card.svg": "12,917",
            "contrib-heatmap.svg": "12,917", "languages-card.svg": "41%", "languages-mobile.svg": "41%",
        }.items():
            with self.subTest(card=card):
                regular, still = (self.request(card, flag) for flag in (False, True))
                labels = [" ".join("".join(t.itertext()) for t in doc.iter(SVG + "text"))
                          for doc in (regular, still)]
                self.assertEqual(labels[0], labels[1])
                self.assertIn(expected, labels[0])
        self.assertTrue(all(call.args == ("soumyachk101",) for call in self.gh.call_args_list))
        self.assertTrue(all(call.args == ("soumya-chk101",) for call in self.lc.call_args_list))

    def test_hero_tracks_each_source_including_zero(self):
        for number in (0, 927, 32107):
            self.github["total"] = number
            self.leetcode["solved"]["All"] = number + 9
            svg = self.request("hero-sc.svg", False)
            figures = [el.text for el in svg.iter(SVG + "text") if el.get("class") == "figure"]
            self.assertEqual(figures[0], f"{number:,}")
            self.assertEqual(figures[2], f"{number + 9:,}")
            self.assertIn("data:font/woff2;base64,", ET.tostring(svg, encoding="unicode"))
            self.assertTrue(any(el.get("href").startswith("data:image/jpeg;base64,")
                                for el in svg.iter(SVG + "image")))
