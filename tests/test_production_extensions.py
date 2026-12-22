import json
import tempfile
import unittest
from pathlib import Path
from PIL import Image
from agents.director import png_bytes
from agents.teleprompter import script_stats, teleprompter_html
from agents.thumbnail import compose_thumbnail, STYLES, SIZE
from agents.presets import read_presets, save_preset, validate_preset
from agents.motion import motion_html

SAMPLE = {"studio":"Signature Newsroom","headline":"Beyond the Headlines","byline":"Sunny",
          "status":"NEWS ANALYSIS","ticker":"Politics and public affairs","show_logo":True}


class TeleprompterTests(unittest.TestCase):
    def test_pace_and_duration(self):
        self.assertEqual(script_stats("word " * 435, 145), (435, 180))

    def test_script_is_escaped(self):
        html = teleprompter_html('</div><script>alert("test")</script>', mirror=True)
        self.assertIn("&lt;script&gt;", html)
        self.assertNotIn('<script>alert(', html)
        self.assertIn("scaleX(-1)", html)
        self.assertIn("requestAnimationFrame", html)

    def test_invalid_options(self):
        for args in (("",145,48), ("a",10,48), ("a",145,200), ("a"*20001,145,48)):
            with self.subTest(args=args[:2]):
                with self.assertRaises(ValueError):
                    teleprompter_html(*args)


class ThumbnailTests(unittest.TestCase):
    def test_styles_and_dimensions(self):
        for style in STYLES:
            with self.subTest(style=style):
                image = compose_thumbnail("Beyond the Headlines", style=style)
                self.assertEqual((image.mode,image.size), ("RGB",SIZE))
                self.assertTrue(png_bytes(image).startswith(b"\x89PNG"))

    def test_photo_remains_visible(self):
        photo = Image.new("RGB", SIZE, "#ffeedd")
        image = compose_thumbnail("Public affairs", background=photo)
        self.assertEqual(image.getpixel((1150,400)), photo.getpixel((1150,400)))
        self.assertNotEqual(image.getpixel((200,400)), photo.getpixel((200,400)))

    def test_logo_preserved(self):
        logo = Image.new("RGBA", (80,40), "red")
        before = logo.tobytes()
        compose_thumbnail("Politics", logo=logo)
        self.assertEqual(logo.tobytes(), before)

    def test_invalid_headline(self):
        for headline in ("", "x"*111, "W"*100):
            with self.assertRaises(ValueError):
                compose_thumbnail(headline)


class PresetTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.path = Path(self.temp.name)/"broadcast-presets.json"

    def tearDown(self):
        self.temp.cleanup()

    def test_roundtrip(self):
        self.assertEqual(read_presets(self.path), {})
        save_preset(self.path, "Sunny – Analysis", SAMPLE)
        self.assertEqual(read_presets(self.path)["Sunny – Analysis"], SAMPLE)

    def test_duplicate_requires_explicit_overwrite(self):
        save_preset(self.path, "News", SAMPLE)
        changed = {**SAMPLE,"byline":"Guest"}
        with self.assertRaises(ValueError):
            save_preset(self.path, "News", changed)
        self.assertEqual(read_presets(self.path)["News"], SAMPLE)
        save_preset(self.path, "News", changed, overwrite=True)
        self.assertEqual(read_presets(self.path)["News"], changed)

    def test_no_approval_in_preset(self):
        with self.assertRaises(ValueError):
            validate_preset({**SAMPLE,"approved":True})
        with self.assertRaises(ValueError):
            validate_preset({**SAMPLE,"studio":"bad studio"})

    def test_malformed_library_not_overwritten(self):
        self.path.write_text("not JSON")
        with self.assertRaises(ValueError):
            save_preset(self.path, "News", SAMPLE)
        self.assertEqual(self.path.read_text(), "not JSON")


class MotionTests(unittest.TestCase):
    def test_motion_export_self_contained(self):
        logo = Image.new("RGBA", (40,40), "red")
        html = motion_html("Headline","Sunny","Public affairs","NEWS ANALYSIS",logo)
        self.assertIn("class=\"layer logo\"", html)
        self.assertIn("class=\"layer lower\"", html)
        self.assertIn("data:image/png;base64,", html)
        self.assertIn("animation:crawl", html)
        self.assertNotIn('class="background"', html)
        self.assertNotIn("https://", html)

    def test_preview_background_only(self):
        html = motion_html(background=Image.new("RGB",(1920,1080),"blue"))
        self.assertIn('class="background"', html)
        self.assertNotIn('id="crawl"', html)

    def test_escape_and_validate(self):
        html = motion_html(ticker='<script>alert("test")</script>')
        self.assertIn("&lt;script&gt;", html)
        self.assertNotIn('<script>alert(', html)
        with self.assertRaises(ValueError):
            motion_html(speed=10)
        with self.assertRaises(ValueError):
            motion_html(status="unknown")

    def test_empty_overlay(self):
        html = motion_html()
        self.assertNotIn('class="layer', html)
        self.assertNotIn('class="ticker"', html)


if __name__ == "__main__":
    unittest.main()
