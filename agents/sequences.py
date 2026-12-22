"""Local, deterministic TTP opening/closing video composition and encoding."""
from dataclasses import dataclass
from pathlib import Path
import shutil
import subprocess
import tempfile
from PIL import Image, ImageDraw, ImageOps
from agents.director import SIZE, _font, _line, BLUE, RED, NAVY, WHITE

FPS = 30
STYLES = ("Signature blue", "Signal red", "Daylight editorial")
KINDS = ("Intro", "Outro")


@dataclass(frozen=True)
class Sequence:
    kind: str
    title: str
    subtitle: str
    style: str = STYLES[0]
    seconds: int = 5

    def __post_init__(self):
        if self.kind not in KINDS or self.style not in STYLES:
            raise ValueError("Unknown sequence type or style.")
        if type(self.seconds) is not int or not 3 <= self.seconds <= 10:
            raise ValueError("Choose a duration of 3–10 seconds.")
        if not isinstance(self.title, str) or not self.title.strip() or len(self.title) > 80:
            raise ValueError("Title must contain 1–80 characters.")
        if not isinstance(self.subtitle, str) or len(self.subtitle) > 100:
            raise ValueError("Subtitle must be at most 100 characters.")


def _smooth(x):
    x = max(0.0, min(1.0, x))
    return x*x*(3-2*x)


def _rgb(value):
    return tuple(int(value[i:i+2], 16) for i in (1, 3, 5))


def _title(draw, text, x, y, width, height, ink):
    """Fit an editorial title into up to three measured lines."""
    for size in range(106, 41, -2):
        font = _font(size, True)
        lines, current = [], ""
        for word in text.split():
            candidate = (current+" "+word).strip()
            if draw.textlength(candidate, font=font) <= width:
                current = candidate
            elif current and draw.textlength(word, font=font) <= width:
                lines.append(current)
                current = word
            else:
                lines = []
                current = ""
                break
        if not current:
            continue
        lines.append(current)
        boxes = [draw.textbbox((0, 0), line, font=font) for line in lines]
        total = sum(b[3]-b[1] for b in boxes) + (len(lines)-1)*15
        if len(lines) <= 3 and total <= height:
            y += (height-total)//2
            for line, (left, top, right, bottom) in zip(lines, boxes):
                draw.text((x-left, y-top), line, font=font, fill=ink)
                y += bottom-top+15
            return
    raise ValueError("Title is too long for the selected layout. Shorten it.")


class SequenceRenderer:
    """Render reusable full-frame layers once, then animate position and opacity."""
    def __init__(self, spec, logo=None, background=None):
        self.spec = spec
        light = spec.style == "Daylight editorial"
        self.accent = RED if spec.style == "Signal red" else BLUE
        self.ink = NAVY if light else WHITE
        self.bg_color = "#e8edf4" if light else NAVY
        self.dark = not light
        # Studio images are optional; dim them for legible title text.
        if background is not None:
            source = ImageOps.fit(background.convert("RGB"), SIZE, Image.Resampling.LANCZOS)
            base = Image.blend(source, Image.new("RGB", SIZE, self.bg_color), 0.84)
        else:
            base = Image.new("RGB", SIZE, self.bg_color)
            gradient = Image.new("RGB", (1920, 1))
            start, end = _rgb(self.bg_color), _rgb("#c8d9ee" if light else "#174170")
            gradient.putdata([tuple(round(a+(b-a)*i/1919) for a,b in zip(start,end)) for i in range(1920)])
            base = gradient.resize(SIZE)
        draw = ImageDraw.Draw(base)
        subtle = "#cfdeee" if light else "#102d50"
        draw.polygon(((1510, 0), (1690, 0), (1170, 1080), (990, 1080)), fill=subtle)
        draw.polygon(((1750, 0), (1920, 0), (1920, 1080), (1260, 1080)), fill=self.accent)
        draw.polygon(((1810, 0), (1860, 0), (1340, 1080), (1290, 1080)), fill=RED)
        draw.rectangle((0, 1040, 1920, 1080), fill=NAVY)
        draw.rectangle((0, 1040, 565, 1050), fill=RED)
        self.base = base
        chrome = Image.new("RGBA", SIZE, (0, 0, 0, 0))
        chrome_draw = ImageDraw.Draw(chrome)
        chrome_draw.rectangle((122, 115, 206, 124), fill=RED)
        _line(chrome_draw, "TELL THE PEOPLE MEDIA", (122, 135, 1230, 50), 37, 28, True, self.ink)
        # The user's original image is never overwritten or traced.
        self.mark = None
        x = 122
        if logo is not None:
            mark = ImageOps.contain(logo.convert("RGBA"), (264, 264), Image.Resampling.LANCZOS)
            tile = Image.new("RGBA", (310, 310), (0, 0, 0, 0))
            ImageDraw.Draw(tile).rounded_rectangle((0, 0, 309, 309), radius=24, fill=WHITE)
            tile.alpha_composite(mark, ((310-mark.width)//2, (310-mark.height)//2))
            self.mark = tile
            x = 490
        title_layer = Image.new("RGBA", SIZE, (0, 0, 0, 0))
        title_draw = ImageDraw.Draw(title_layer)
        _title(title_draw, spec.title, x, 305, 1455-x, 280, self.ink)
        title_draw.rectangle((x, 625, x+150, 636), fill=RED)
        _line(title_draw, spec.subtitle, (x, 660, 1455-x, 100), 46, 24, False, self.ink)
        self.chrome = chrome
        self.title = title_layer

    def frame(self, time):
        if not isinstance(time, (int, float)) or not 0 <= time <= self.spec.seconds:
            raise ValueError("Frame time out of range.")
        image = self.base.copy()
        # A subtle sweeping accent introduces the graphic without strobing.
        sweep = int(-330 + 2350*_smooth(time/1.15))
        if time < 1.15:
            ImageDraw.Draw(image).polygon(((sweep, 0), (sweep+76, 0),
                                           (sweep-420, 1080), (sweep-496, 1080)),
                                          fill=self.accent)
        if time >= 0.12:
            self._paste(image, self.chrome, (0, 0), _smooth((time-.12)/.60))
        if self.mark is not None and time >= 0.20:
            a = _smooth((time-.20)/.95)
            self._paste(image, self.mark, (int(122-150*(1-a)), 345), a)
        if time >= 0.45:
            a = _smooth((time-.45)/.85)
            self._paste(image, self.title, (int(95*(1-a)), 0), a)
        if self.spec.kind == "Outro":
            fade = _smooth((time-(self.spec.seconds-.70))/.70)
            if fade:
                image = Image.blend(image, Image.new("RGB", SIZE, NAVY), fade)
        return image

    @staticmethod
    def _paste(base, layer, position, opacity):
        if opacity <= 0:
            return
        mask = layer.getchannel("A")
        if opacity < 1:
            mask = mask.point([round(i*opacity) for i in range(256)])
        base.paste(layer, position, mask)


def find_ffmpeg():
    """Prefer a local bundled encoder, then a system executable."""
    try:
        import imageio_ffmpeg
        executable = imageio_ffmpeg.get_ffmpeg_exe()
        if executable:
            return executable
    except (ImportError, RuntimeError, OSError):
        pass
    return shutil.which("ffmpeg")


def render_mp4(renderer, executable=None, progress=None):
    """Stream RGB frames directly to local H.264 encoder; never create a frame dump."""
    ffmpeg = executable or find_ffmpeg()
    if not ffmpeg:
        raise RuntimeError("FFmpeg not found. Install imageio-ffmpeg in the SPECTRA environment.")
    total = renderer.spec.seconds*FPS
    with tempfile.TemporaryDirectory(prefix="spectra-sequence-") as directory:
        output = Path(directory)/"sequence.mp4"
        log = Path(directory)/"ffmpeg.log"
        command = [str(ffmpeg), "-hide_banner", "-loglevel", "error", "-nostdin", "-y",
                   "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", "1920x1080",
                   "-r", str(FPS), "-i", "pipe:0", "-an", "-c:v", "libx264",
                   "-preset", "veryfast", "-threads", "4", "-crf", "20",
                   "-pix_fmt", "yuv420p", "-movflags", "+faststart", str(output)]
        with log.open("wb") as errors:
            process = subprocess.Popen(command, stdin=subprocess.PIPE, stdout=subprocess.DEVNULL,
                                       stderr=errors)
            try:
                for index in range(total):
                    # Sample the final closing fade exactly at its end.
                    t = index*renderer.spec.seconds/(total-1)
                    process.stdin.write(renderer.frame(t).tobytes())
                    if progress and (index % 15 == 0 or index == total-1):
                        progress((index+1)/total)
                process.stdin.close()
                code = process.wait(timeout=60)
            except (BrokenPipeError, subprocess.TimeoutExpired) as exc:
                raise RuntimeError("FFmpeg stopped while encoding. Check that H.264 encoding is available.") from exc
            finally:
                if process.poll() is None:
                    process.kill()
                    process.wait()
                if not process.stdin.closed:
                    try:
                        process.stdin.close()
                    except BrokenPipeError:
                        pass
        if code != 0 or not output.exists() or output.stat().st_size == 0:
            raise RuntimeError("FFmpeg could not create the MP4. Check the local encoder installation.")
        return output.read_bytes()
