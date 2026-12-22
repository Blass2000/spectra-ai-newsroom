import unittest
import tempfile
import json
from agents.bridge import export_job, prompt, validate_result, save_result

class BridgeTests(unittest.TestCase):
    def sample(self):
        return dict(topic="Example",title="Title",script="Draft",description="Description",keywords=["policy"],sources=[{"url":"https://example.org","claim":"Example claim"}],limitations=[])
    def test_export(self):
        job=export_job({"topic":"Example"},{"sources":[{"url":"https://example.org"}],"angles":["Why?"]},[])
        self.assertEqual(job["source_links"][0]["url"],"https://example.org")
        self.assertIn("Human approval",prompt(job))
    def test_valid(self):
        self.assertEqual(validate_result(self.sample(),"Example")["status"],"UNVERIFIED_DRAFT")
    def test_wrong_topic(self):
        with self.assertRaises(ValueError): validate_result(self.sample(),"Other")
    def test_missing_sources(self):
        data=self.sample()
        data["sources"]=[]
        with self.assertRaises(ValueError): validate_result(data,"Example")
    def test_storage(self):
        with tempfile.TemporaryDirectory() as folder:
            data=validate_result(self.sample(),"Example")
            path=save_result(data,folder)
            self.assertEqual(json.loads(path.read_text(encoding="utf-8")),data)
            self.assertNotEqual(path,save_result(data,folder))
