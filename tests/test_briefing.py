import unittest
from datetime import datetime, timezone
from briefing import run
class BriefingTests(unittest.TestCase):
    def test_partial_failure(self):
        def fetch(url):
            if "bad" in url:
                raise OSError()
            return b"<rss><channel><item><title>Example policy</title><link>https://example.org/a</link><pubDate>Sun, 20 Dec 2026 14:00:00 GMT</pubDate></item></channel></rss>"
        result=run([{"name":"Good","url":"https://good.example/rss"},{"name":"Bad","url":"https://bad.example/rss"}],fetch,datetime(2026,12,20,15,tzinfo=timezone.utc))
        self.assertEqual(result["candidate_count"],1)
        self.assertEqual(result["health"][1]["status"],"error")
        self.assertEqual(result["ideas"][0]["status"],"RESEARCH_REQUIRED")
