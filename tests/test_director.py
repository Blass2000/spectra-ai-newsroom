import tempfile
import unittest
from pathlib import Path
from PIL import Image
from agents.director import SIZE, compose_overlay, compose_frame, load_image, png_bytes, save_logo


class DirectorTests(unittest.TestCase):
    def test_empty_transparent_overlay(self):
        overlay = compose_overlay()
        self.assertEqual((overlay.size, overlay.mode), (SIZE, "RGBA"))
        self.assertIsNone(overlay.getbbox())

    def test_composition_leaves_host_area_clear(self):
        overlay = compose_overlay("A policy briefing", "Main host", "Today's headlines", "NEWS ANALYSIS",
                                  Image.new("RGBA", (50, 40), "blue"))
        self.assertEqual(overlay.getpixel((960, 440))[3], 0)
        for point in ((65, 100), (1000, 870), (1000, 980), (1800, 80)):
            self.assertEqual(overlay.getpixel(point)[3], 255)

    def test_flatten_preserves_background_and_inputs(self):
        background = Image.new("RGB", SIZE, "#aaaaaa")
        overlay = compose_overlay("A headline")
        frame = compose_frame(background, overlay)
        self.assertEqual(frame.mode, "RGB")
        self.assertEqual(frame.getpixel((960, 440)), (170, 170, 170))
        self.assertNotEqual(frame.getpixel((300, 970)), background.getpixel((300, 970)))
        self.assertEqual(background.getpixel((300, 970)), (170, 170, 170))

    def test_roundtrip_transparency(self):
        overlay = compose_overlay("Breaking news review", status="NEWS ANALYSIS")
        decoded = load_image(png_bytes(overlay))
        self.assertEqual(decoded.getpixel((960, 440)), (0, 0, 0, 0))
        self.assertEqual(decoded.size, SIZE)

    def test_logo_master_is_exact_and_not_mutated(self):
        mark = Image.new("RGBA", (31, 45), (12, 34, 56, 200))
        data = png_bytes(mark)
        with tempfile.TemporaryDirectory() as temp:
            path = Path(temp) / "assets" / "logo-master"
            save_logo(data, path)
            compose_overlay(logo=load_image(path.read_bytes()))
            self.assertEqual(path.read_bytes(), data)

    def test_invalid_logo_does_not_replace_master(self):
        with tempfile.TemporaryDirectory() as temp:
            path = Path(temp) / "logo-master"
            data = png_bytes(Image.new("RGB", (12, 12), "white"))
            save_logo(data, path)
            with self.assertRaises(OSError):
                save_logo(b"not an image", path)
            self.assertEqual(path.read_bytes(), data)

    def test_invalid_status_or_dimensions(self):
        with self.assertRaises(ValueError):
            compose_overlay(status="UNRECOGNIZED")
        with self.assertRaises(ValueError):
            compose_frame(Image.new("RGB", (100, 100)), compose_overlay())

    def test_text_validation(self):
        with self.assertRaises(ValueError):
            compose_overlay("x" * 141)
        with self.assertRaises(ValueError):
            compose_overlay(ticker="W" * 180)
        self.assertEqual(compose_overlay("International affairs — today's context").size, SIZE)

    def test_reject_unsupported_and_animated_images(self):
        from io import BytesIO
        image = Image.new("RGB", (10, 10), "red")
        buffer = BytesIO()
        image.save(buffer, format="GIF", save_all=True,
                   append_images=[Image.new("RGB", (10, 10), "blue")])
        with self.assertRaises(ValueError):
            load_image(buffer.getvalue())


if __name__ == "__main__":
    unittest.main()
