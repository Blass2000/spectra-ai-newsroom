import unittest
from agents.newsworthiness import rank
def candidate(title):
    return {"title":title,"score":50,"sources":[{"url":"https://example.org/a"}]}
class NewsworthinessTests(unittest.TestCase):
    def test_noise(self):
        self.assertEqual(rank([candidate("Dallas Cowboys live score")]),[])
    def test_politics(self):
        self.assertEqual(rank([candidate("Iraq border deal")])[0]["categories"],["International politics"])
    def test_category_filter(self):
        self.assertEqual(rank([candidate("Iraq border deal")],["US politics"]),[])
    def test_weights(self):
        with self.assertRaises(ValueError): rank([],weights=(1,2,3,4,5))
    def test_other(self):
        self.assertEqual(len(rank([candidate("Winter waves")],include_other=True)),1)
    def test_aggregator(self):
        c=candidate("Congress budget bill")
        c["sources"]=[{"url":"https://news.google.com/rss/articles/a"}]
        self.assertEqual(rank([c])[0]["publisher_domains"],[])
