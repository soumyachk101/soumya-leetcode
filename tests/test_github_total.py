"""Preserve GitHub's official profile total across all three service data sources.

[INPUT]: Mocked GraphQL, public calendar and saved snapshot responses.
[OUTPUT]: Regression checks for unequal totals, invalid data and backward compatibility.
[POS]: Exercises api.index before the portfolio and classic card renderers consume the snapshot.
[PROTOCOL]: Update this header on change, then check AGENTS.md
"""

import os
import unittest
from unittest.mock import Mock, patch

import requests

from api import index

DAY = {"date": "2026-12-20", "level": 1, "count": 7}
HTML = """
<h2 id="js-contribution-activity-description">
  1,234
  contributions in the last year
</h2>
<table><tr><td class="ContributionCalendar-day" id="a" data-date="2026-12-20" data-level="1"></td></tr></table>
<tool-tip for="a">7 contributions on December 20th.</tool-tip>
"""


def graphql(total):
    calendar = {
        "totalContributions": total,
        "weeks": [{"contributionDays": [
            {"date": DAY["date"], "contributionLevel": "FIRST_QUARTILE", "contributionCount": DAY["count"]}
        ]}],
    }
    result = {"data": {"user": {"contributionsCollection": {"contributionCalendar": calendar}}}}
    return Mock(status_code=200, json=lambda: result)


class GitHubTotalTests(unittest.TestCase):
    def setUp(self):
        self.enterContext(patch.dict(index.GH_DATA_CACHE, clear=True))
        self.enterContext(patch.dict(os.environ, {"GH_TOKEN": "", "GITHUB_TOKEN": ""}))
        self.get = self.enterContext(patch.object(index.requests, "get"))
        self.post = self.enterContext(patch.object(index.requests, "post"))

    def test_graphql_uses_total_contributions(self):
        self.post.return_value = graphql(1234)
        data = index.fetch_github_contributions_graphql("example", "fixture")
        self.assertIn("totalContributions", self.post.call_args.kwargs["json"]["query"])
        self.assertEqual(data["total"], 1234)
        self.assertEqual(data["days"], [DAY])
        self.assertEqual(data["longest_streak"], 1)

    def test_public_html_uses_profile_headline(self):
        self.get.return_value = Mock(text=HTML)
        data = index.fetch_github_contributions("example")
        self.assertEqual(data["total"], 1234)
        self.assertEqual(data["best_day"], DAY)
        self.assertEqual(data["current_streak"], 1)

    def test_invalid_graphql_total_falls_back_to_html(self):
        self.get.return_value = Mock(text=HTML)
        for invalid in (-1, True, None, "1234"):
            with self.subTest(total=invalid), patch.dict(os.environ, {"GH_TOKEN": "fixture"}):
                index.GH_DATA_CACHE.clear()
                self.post.return_value = graphql(invalid)
                self.assertEqual(index.fetch_github_contributions("example")["total"], 1234)

    def test_saved_total_and_legacy_snapshot(self):
        for fields, expected in (({"total": 1234}, 1234), ({}, 7)):
            with self.subTest(snapshot=fields):
                index.GH_DATA_CACHE.clear()
                saved = {"username": index.PROFILE_GITHUB, "days": [DAY], "fetched": DAY["date"], **fields}
                self.get.side_effect = [requests.ConnectionError(), Mock(json=Mock(return_value=saved))]
                self.assertEqual(index.fetch_github_contributions()["total"], expected)

    def test_zero_and_invalid_saved_total(self):
        zero = {**DAY, "count": 0, "level": 0}
        self.assertEqual(index.github_snapshot("example", [zero], total=0)["total"], 0)
        with self.assertRaises(ValueError):
            index.github_snapshot("example", [DAY], total=-1)
