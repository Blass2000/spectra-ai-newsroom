import unittest
from agents.research import related,research_brief
class ResearchTests(unittest.TestCase):
    def test_related(self):
        story={"topic":"Senate defense spending bill","sources":[{"url":"https://a.example/1"}],"angles":[]}
        candidates=[{"title":"Senate defense bill stalls","sources":[{"url":"https://b.example/2"}]},{"title":"Football score","sources":[{"url":"https://c.example/3"}]}]
        self.assertEqual([x["url"] for x in related(story,candidates)],["https://b.example/2"])
    def test_brief(self):
        story={"topic":"Budget","sources":[],"angles":["What changed?"]}
        self.assertIn("No reviewed evidence entered",research_brief(story,[]))
