import unittest
from agents.veritas import review
from agents.editor import ideas
from agents.scribe import assignment
class EditorialTests(unittest.TestCase):
    def test_unverified(self):
        self.assertEqual(review([{"text":"Example"}])[0]["status"],"UNVERIFIED")
    def test_conflict(self):
        evidence=[{"url":"https://a.example","excerpt":"Example","stance":s} for s in ("supports","contradicts")]
        self.assertEqual(review([{"text":"Example","evidence":evidence}])[0]["status"],"CONFLICTING_EVIDENCE")
    def test_ideas(self):
        self.assertEqual(ideas([{"title":"Example","sources":[],"score":10}])[0]["status"],"RESEARCH_REQUIRED")
    def test_duration(self):
        self.assertEqual(assignment("Example",[],5)["target_words"],725)
        with self.assertRaises(ValueError):
            assignment("Example",[],6)
