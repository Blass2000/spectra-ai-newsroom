import unittest
from agents.cluster import cluster
class ClusterTests(unittest.TestCase):
    def test_related(self):
        a={"title":"Senate committee releases annual budget report","sources":[{"url":"https://a.example"}]}
        b={"title":"Senate committee releases annual budget report today","sources":[{"url":"https://b.example"}]}
        self.assertEqual(len(cluster([a,b])),1)
        self.assertEqual(len(cluster([a,b])[0]["sources"]),2)
    def test_distinct(self):
        self.assertEqual(len(cluster([{"title":"Budget report","sources":[]},{"title":"Court decision","sources":[]}])),2)
