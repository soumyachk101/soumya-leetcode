"""Offline regression checks for the five live telemetry renderers."""

from datetime import date, timedelta
import re
import unittest
from xml.etree import ElementTree as ET

from profile_activity import render_github_heatmap_svg, render_github_streak_svg, render_streak_svg
from profile_leetcode import render_badges_art, render_card_svg

SVG = "{http://www.w3.org/2000/svg}"


def fixtures():
    github = {
        "username": "github-fixture", "fetched": "2026-12-11", "total": 12917,
        "current_streak": 254, "longest_streak": 254, "best_day": {"count": 769},
        "days": [
            {"date": (date(2025, 12, 11) + timedelta(days=i)).isoformat(),
             "level": i % 5, "count": i % 13}
            for i in range(366)
        ],
    }
    leetcode = {
        "username": "leetcode-fixture",
        "solved": {"All": 465, "Easy": 167, "Medium": 207, "Hard": 91},
        "totals": {"All": 4138, "Easy": 979, "Medium": 2160, "Hard": 999},
        "ranking": 256615,
        "calendar": {"active_days": 236, "max_streak": 214},
        "badges": [
            {"name": "Annual Badge", "displayName": "200 Days Badge 2026", "creationDate": "2026-11-05",
             "icon": "/unused.png"},
            {"name": "Daily Coding Challenge", "displayName": "November <Challenge>",
             "creationDate": "2026-11-30", "icon": "/unused2.png"},
        ],
    }
    return github, leetcode


def cases(gh, lc):
    return (
        ("progress", lambda static: render_card_svg(lc, static), ("465", "207", "91")),
        ("medals", lambda static: render_badges_art(lc, static, {}), ("200", "November")),
        ("cadence", lambda static: render_streak_svg(lc, static), ("236", "214", "465")),
        ("streak", lambda static: render_github_streak_svg(gh, static), ("12,917", "254")),
        ("heatmap", lambda static: render_github_heatmap_svg(gh, static), ("12,917",)),
    )


class TelemetryCardsTest(unittest.TestCase):
    def validate_svg(self, raw):
        root = ET.fromstring(raw)
        self.assertEqual(root.tag, SVG + "svg")
        self.assertEqual(root.get("role"), "img")
        self.assertTrue(root.findtext(SVG + "title"))
        self.assertGreater(float(root.get("height")), 0)
        self.assertGreater(float(root.get("width")), 0)
        self.assertFalse(root.findall(".//" + SVG + "script"))
        for el in root.iter():
            for attr, value in el.attrib.items():
                name = attr.rsplit("}", 1)[-1].lower()
                self.assertFalse(name.startswith("on"))
                if name == "href":
                    self.assertTrue(value.startswith(("data:image/png;base64,", "#")))
        return root

    def test_metrics_and_static_equivalence(self):
        for key, render, values in cases(*fixtures()):
            with self.subTest(card=key):
                animated, static = render(False), render(True)
                doc_a = self.validate_svg(animated)
                doc_b = self.validate_svg(static)
                self.assertEqual(doc_a.get("viewBox"), doc_b.get("viewBox"))
                a_text = [t.text for t in doc_a.iter(SVG + "text")]
                b_text = [t.text for t in doc_b.iter(SVG + "text")]
                self.assertEqual(a_text, b_text)
                for value in values:
                    self.assertIn(value, " ".join(x for x in a_text if x))
                self.assertIn("prefers-reduced-motion", animated)
                self.assertRegex(animated, r"@keyframes\s+")
                self.assertNotRegex(static, r"@keyframes\s+")
                self.assertNotRegex(animated, r"\binfinite\b")

    def test_empty_and_punctuated_data(self):
        gh, lc = fixtures()
        gh.update(username='A & B <test>', days=[])
        lc.update(username='A & B <test>', solved={}, totals={}, ranking=None, calendar={})
        for key, render, _ in cases(gh, lc):
            with self.subTest(card=key):
                raw = render(False)
                self.validate_svg(raw)
                self.assertNotRegex(raw, re.compile(r"(?:^|[=\s])(?:nan|infinity)(?:[\s<\"]|$)", re.I))


if __name__ == "__main__":
    unittest.main()
