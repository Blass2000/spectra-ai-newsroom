import unittest
from unittest.mock import patch
from PIL import Image
from agents.director import SIZE
from agents.sequences import Sequence, SequenceRenderer, STYLES, find_ffmpeg, render_mp4


class SequenceTests(unittest.TestCase):
    def test_defaults_and_validation(self):
        self.assertEqual(Sequence("Intro", "Headline", "Context").seconds, 5)
        for args in (("Unknown","Headline","",STYLES[0],5),
                     ("Intro"," ","",STYLES[0],5),
                     ("Intro","x"*81,"",STYLES[0],5),
                     ("Intro","Headline","x"*101,STYLES[0],5),
                     ("Intro","Headline","",STYLES[0],11),
                     ("Intro","Headline","","bad",5)):
            with self.subTest(args=args):
                with self.assertRaises(ValueError):
                    Sequence(*args)

    def test_each_style_full_hd_rgb(self):
        for style in STYLES:
            with self.subTest(style=style):
                r = SequenceRenderer(Sequence("Intro","Beyond the Headlines","News • Analysis",style))
                self.assertEqual((r.frame(1.65).size, r.frame(1.65).mode),(SIZE,"RGB"))

    def test_intro_reveals_and_holds(self):
        r = SequenceRenderer(Sequence("Intro","Beyond the Headlines","News • Analysis"))
        self.assertNotEqual(r.frame(0).tobytes(),r.frame(1.65).tobytes())
        self.assertEqual(r.frame(2).tobytes(),r.frame(5).tobytes())

    def test_outro_fades_to_navy(self):
        r = SequenceRenderer(Sequence("Outro","Thank you","Subscribe"))
        self.assertNotEqual(r.frame(2).tobytes(),r.frame(5).tobytes())
        self.assertEqual(r.frame(5).getextrema(),((7,7),(24,24),(47,47)))

    def test_logo_and_background_unchanged(self):
        logo = Image.new("RGBA",(100,80),(255,0,0,128))
        bg = Image.new("RGB",(640,360),"blue")
        before = (logo.tobytes(),bg.tobytes())
        r = SequenceRenderer(Sequence("Intro","TTP","News"), logo, bg)
        r.frame(2)
        self.assertEqual((logo.tobytes(),bg.tobytes()),before)
        self.assertEqual(r.mark.size,(310,310))

    def test_invalid_frame_times(self):
        r = SequenceRenderer(Sequence("Intro","TTP","News"))
        for time in (-1,6,float("nan")):
            with self.assertRaises(ValueError):
                r.frame(time)

    def test_unfittable_title(self):
        with self.assertRaises(ValueError):
            SequenceRenderer(Sequence("Intro","W"*80,"News"),Image.new("RGBA",(80,80),"red"))

    def test_missing_encoder(self):
        r = SequenceRenderer(Sequence("Intro","TTP","News"))
        with patch("agents.sequences.find_ffmpeg",return_value=None):
            with self.assertRaisesRegex(RuntimeError,"FFmpeg not found"):
                render_mp4(r)

    @unittest.skipUnless(find_ffmpeg(), "Local FFmpeg is not installed")
    def test_mp4_encoding(self):
        progress = []
        r = SequenceRenderer(Sequence("Intro","SPECTRA","Test sequence",seconds=3))
        video = render_mp4(r,progress=progress.append)
        self.assertEqual(video[4:8],b"ftyp")
        self.assertIn(b"moov",video)
        self.assertIn(b"mdat",video)
        self.assertEqual(progress[-1],1.0)


if __name__ == "__main__":
    unittest.main()
