"""Exercise live and fallback language selection without contacting GitHub.

[INPUT]: Mock HTTP responses provide project links, language maps and dated snapshots.
[OUTPUT]: Regression checks for public scope, cache lifetime, fallback freshness and shares across all returned languages.
[POS]: These tests isolate portfolio_sources from the WSGI endpoint and the network.
[PROTOCOL]: Update this header on change, then check AGENTS.md
"""

import json
import os
import unittest
from datetime import UTC, datetime, timedelta
from unittest.mock import patch

import requests

import portfolio_sources as sources

README = """
<a href="https://github.com/owner/first"><picture><img src="./assets/card-one.svg"></picture></a>
<a href="https://github.com/owner/first"><img src="./assets/card-again.svg"></a>
<a href="https://github.com/owner/second"><img src="assets/card-two.svg"></a>
<a href="https://github.com/owner/project/pull/37"><img src="./assets/card-pr.svg"></a>
<a href="https://project.vercel.app/"><img src="./assets/card-demo.svg"></a>
"""


def response(data, status=200):
    reply = requests.Response()
    reply.status_code = status
    reply._content = (data if isinstance(data, str) else json.dumps(data)).encode()
    reply.encoding = "utf-8"
    return reply


def saved(age=timedelta(hours=1)):
    return {
        "repositories": {"owner/first": {"Go": 3, "C++": 1, "Rust": 6}},
        "fetched": (datetime.now(UTC) - age).isoformat(),
        "percentages": {"Rust": 100},
    }


class PortfolioSourcesTest(unittest.TestCase):
    def setUp(self):
        self.enterContext(patch.object(sources, "_cache", None))
        self.clock = self.enterContext(patch.object(sources, "monotonic", return_value=10))
        self.get = self.enterContext(patch.object(requests.Session, "get", autospec=True))

    def expire(self):
        self.clock.return_value += sources.CACHE_TTL

    @patch.dict(os.environ, {"GITHUB_TOKEN": "unused", "GH_TOKEN": "unused"})
    def test_anonymous_selection_rounding_and_refresh(self):
        self.get.side_effect = [
            response(README), response({"Rust": 1}), response({"Swift": 2}),
            response(README), response({"Python": 9}), response({"TypeScript": 1}),
        ]
        first = sources.fetch_languages()
        self.assertEqual(first["percentages"]["Rust"], 33.3)
        self.assertEqual(first["percentages"]["Swift"], 66.7)
        self.assertEqual(sources.fetch_languages(), first)
        self.assertEqual([c.args[1] for c in self.get.call_args_list], [
            sources.README_URL,
            "https://api.github.com/repos/owner/first/languages",
            "https://api.github.com/repos/owner/second/languages",
        ])
        for call in self.get.call_args_list:
            session = call.args[0]
            self.assertFalse(session.trust_env)
            self.assertNotIn("Authorization", session.headers)
            self.assertFalse(call.kwargs["allow_redirects"])
            self.assertGreater(call.kwargs["timeout"], 0)
        self.expire()
        self.assertEqual(sources.fetch_languages()["percentages"]["Python"], 90)

    def test_incomplete_live_data_uses_one_complete_committed_snapshot(self):
        fallback = saved()
        self.get.side_effect = [response(README), response({"Python": 9}), response({}, 403), response(fallback)]
        actual = sources.fetch_languages()
        self.assertEqual(self.get.call_args.args[1], sources.SNAPSHOT_URL)
        self.assertEqual(actual["fetched"], fallback["fetched"])
        self.assertEqual(actual["percentages"]["Go"], 30)
        self.assertEqual(actual["percentages"]["C++"], 10)
        self.assertEqual(actual["percentages"]["Rust"], 60)
        self.assertEqual(actual["repositories"], fallback["repositories"])
        self.assertEqual(sources.fetch_languages(), actual)
        self.assertEqual(self.get.call_count, 4)

    def test_fallback_preserves_the_freshest_measurement_and_expires(self):
        newer, older = saved(), saved(timedelta(hours=4))
        self.get.side_effect = [
            requests.Timeout(), response(older),
            response("missing links"), response(newer),
            response({}, 429), response(older),
            requests.Timeout(), requests.Timeout(),
        ]
        self.assertEqual(sources.fetch_languages()["fetched"], older["fetched"])
        for _ in range(3):
            self.expire()
            self.assertEqual(sources.fetch_languages()["fetched"], newer["fetched"])
        self.expire()
        with patch.object(sources, "MAX_AGE", timedelta(minutes=1)):
            self.get.side_effect = requests.Timeout()
            with self.assertRaisesRegex(ValueError, "no recent snapshot"):
                sources.fetch_languages()

    def test_unusable_sources_do_not_seed_the_cache(self):
        for invalid in (
            None, {}, {"repositories": []}, saved(sources.MAX_AGE + timedelta(hours=1)),
            saved() | {"pinned": {"owner/first": "old"}},
            saved() | {"repositories": {"owner/first": {"Rust": -1}}},
            saved() | {"fetched": "not a date"},
        ):
            with self.subTest(snapshot=invalid):
                self.get.side_effect = [response(README), response({"Rust": True}), response({}), response(invalid)]
                with self.assertRaisesRegex(ValueError, "language data unavailable"):
                    sources.fetch_languages()
                self.assertIsNone(sources._cache)

    def test_nearly_expired_fallback_does_not_get_a_full_cache_lifetime(self):
        last_minute = saved(sources.MAX_AGE - timedelta(minutes=1))
        self.get.side_effect = [
            requests.Timeout(), response(last_minute),
            response(README), response({"Swift": 1}), response({"Swift": 2}),
        ]
        self.assertEqual(sources.fetch_languages()["fetched"], last_minute["fetched"])
        self.clock.return_value += 61
        self.assertEqual(sources.fetch_languages()["percentages"]["Swift"], 100)


if __name__ == "__main__":
    unittest.main()
