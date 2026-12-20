import unittest
from agents.radar import discover, timestamp, parse_feed

NOW = timestamp("2026-12-20T15:00:00Z")
def record(title="Example", url="https://a.example/1", published="2026-12-20T14:00:00Z"):
    return dict(title=title, url=url, published=published)

class RadarTests(unittest.TestCase):
    def test_grouping(self):
        result = discover([record(), record("EXAMPLE!", "https://b.example/2")], NOW)
        self.assertEqual(len(result), 1)
        self.assertEqual(result[0]["score"], 57)
        self.assertEqual(result[0]["status"], "UNVERIFIED")
    def test_duplicate(self):
        self.assertEqual(len(discover([record(),record()], NOW)[0]["sources"]), 1)
    def test_old_future(self):
        self.assertEqual(discover([record(published="2026-12-17T14:00:00Z"),record(published="2026-12-21T14:00:00Z")], NOW), [])
    def test_invalid(self):
        self.assertEqual(discover([{},record(url="file:///tmp/a"),record(published="2026-12-20T14:00:00"),record(title="!!!")], NOW), [])
    def test_ranking(self):
        result = discover([record("Older",published="2026-12-20T10:00:00Z"),record("Newer")], NOW)
        self.assertEqual(result[0]["title"], "Newer")
    def test_rss(self):
        data = b"<rss><channel><item><title>Example</title><link>https://a.example/1</link><pubDate>Sun, 20 Dec 2026 14:00:00 GMT</pubDate></item></channel></rss>"
        self.assertEqual(len(discover(parse_feed(data), NOW)),1)
    def test_atom(self):
        data = b'<feed xmlns="http://www.w3.org/2005/Atom"><entry><title>Example</title><link href="https://a.example/1"/><updated>2026-12-20T14:00:00Z</updated></entry></feed>'
        self.assertEqual(len(discover(parse_feed(data), NOW)),1)
