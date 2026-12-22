import unittest
import json
from agents.bridge import parse_import

class ImportTests(unittest.TestCase):
    def test_strict_preserved(self):
        data={"script":"Line one\nLine two", "url":"https://example.com", "literal":"&#x20;"}
        self.assertEqual(parse_import(json.dumps(data)),data)

    def test_clipboard_artifacts(self):
        raw="{\\\n&#x20; \"topic\": \"News\",\\\n&#x20; \"url\": \"https\\://www\\.example.com\",\\\n&#x20; \"script\": \"First\\nSecond\"\\\n}"
        self.assertEqual(parse_import(raw),{"topic":"News","url":"https://www.example.com","script":"First\nSecond"})

    def test_fenced(self):
        fence=chr(96)*3
        self.assertEqual(parse_import(fence+'json\n{"topic":"News"}\n'+fence),{"topic":"News"})

    def test_invalid(self):
        with self.assertRaisesRegex(ValueError,"Invalid editorial JSON"):
            parse_import("{'topic':'News'}")
