"""Offline WSGI contract for the eight SVGs embedded in the GitHub profile."""

from unittest.mock import patch
from xml.etree import ElementTree
import unittest
from urllib.parse import urlencode

from api import index
from test_telemetry_cards import fixtures

SVG_TAG = "{http://www.w3.org/2000/svg}svg"
LC = {"user": "leetcode-fixture"}
GH = {"gh_user": "github-fixture"}
ROUTES = {
    "/card.svg": (LC, "465"),
    "/badges.svg": (LC, "200"),
    "/streak.svg": (LC, "465"),
    "/github-streak.svg": (GH, "12,917"),
    "/github-heatmap.svg": (GH, "12,917"),
    "/info-card.svg": (GH, "12,917"),
    "/highlights.svg": (LC | GH, "465"),
    "/visitor.svg": (GH, "658"),
}


class SVGServiceContractTests(unittest.TestCase):
    def test_every_profile_route_returns_svg_in_both_motion_modes(self):
        gh, lc = fixtures()
        with (
            patch.object(index, "fetch_leetcode", return_value=lc) as fetch_lc,
            patch.object(index, "fetch_github_contributions", return_value=gh) as fetch_gh,
            patch.object(index, "fetch_profile_views", return_value="658") as fetch_views,
            patch.object(index, "collect_badge_icons", return_value={}),
        ):
            for route, (query, expected) in ROUTES.items():
                for still in (False, True):
                    with self.subTest(route=route, still=still):
                        capture = {}
                        def start_response(status, headers):
                            capture.update(status=status, headers=dict(headers))
                        args = query | ({"static": "1"} if still else {})
                        body = b"".join(index.app(
                            {"PATH_INFO": route, "QUERY_STRING": urlencode(args)}, start_response,
                        )).decode()
                        self.assertEqual(capture["status"], "200 OK")
                        self.assertEqual(capture["headers"]["Content-Type"], "image/svg+xml; charset=utf-8")
                        self.assertEqual(ElementTree.fromstring(body).tag, SVG_TAG)
                        self.assertNotIn("Profile data unavailable", body)
                        self.assertIn(expected, body)
                        self.assertIn("no-store" if route == "/visitor.svg" else "max-age=60",
                                      capture["headers"]["Cache-Control"])
                        self.assertEqual("@keyframes" not in body, still)
            self.assertTrue(all(c.args == ("leetcode-fixture",) for c in fetch_lc.call_args_list))
            self.assertTrue(all(c.args == ("github-fixture",) for c in fetch_gh.call_args_list))
            self.assertEqual([c.args for c in fetch_views.call_args_list],
                             [("github-fixture",), ("github-fixture",)])


if __name__ == "__main__":
    unittest.main()
