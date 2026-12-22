"""DIRECTOR: deterministic, offline 1080p broadcast graphics."""
from io import BytesIO
from pathlib import Path
from tempfile import NamedTemporaryFile
from PIL import Image, ImageDraw, ImageFont, ImageOps
from agents.identity import PALETTE

SIZE = (1920, 1080)
STATUSES = ("None", "NEWS ANALYSIS", "BREAKING NEWS", "LIVE")
MAX_BYTES = 20 * 1024 * 1024
MAX_PIXELS = 24_000_000
NAVY = PALETTE["Broadcast Navy"]
BLUE = PALETTE["Patriot Blue"]
RED = PALETTE["Signal Red"]
WHITE = PALETTE["Pure White"]


def logo_path():
    return Path.home() / ".spectra" / "brand-assets" / "logo-master"


def load_image(data):
    """Decode only bounded, static raster files; preserve alpha and orientation."""
    if not data or len(data) > MAX_BYTES:
        raise ValueError("Choose an image no larger than 20 MB.")
    with Image.open(BytesIO(data)) as original:
        if original.format not in {"PNG", "JPEG", "WEBP"}:
            raise ValueError("Choose a PNG, JPEG or WebP image.")
        if original.width * original.height > MAX_PIXELS:
            raise ValueError("Image exceeds 24 megapixels.")
        if getattr(original, "n_frames", 1) != 1:
            raise ValueError("Choose a still image, not an animation.")
        return ImageOps.exif_transpose(original).convert("RGBA")


def save_logo(data, path):
    """Validate and atomically store the exact user-supplied master bytes."""
    load_image(data)
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    temporary = None
    try:
        with NamedTemporaryFile(dir=path.parent, delete=False) as file:
            temporary = Path(file.name)
            file.write(data)
        temporary.replace(path)
    finally:
        if temporary is not None:
            temporary.unlink(missing_ok=True)


def _font(size, bold=False):
    candidates = (
        ["arialbd.ttf", "segoeuib.ttf", "DejaVuSans-Bold.ttf"] if bold else
        ["arial.ttf", "segoeui.ttf", "DejaVuSans.ttf"]
    )
    for name in candidates:
        try:
            return ImageFont.truetype(name, size)
        except OSError:
            pass
    return ImageFont.load_default(size=size)


def _line(draw, text, box, max_size, min_size, bold=False, color=WHITE):
    """Fit text within the requested rectangle; never silently omit copy."""
    x, y, w, h = box
    text = " ".join(text.split())
    if not text:
        return
    for size in range(max_size, min_size - 1, -2):
        font = _font(size, bold)
        left, top, right, bottom = draw.textbbox((0, 0), text, font=font)
        if right - left <= w and bottom - top <= h:
            draw.text((x - left, y + (h - (bottom - top)) // 2 - top),
                      text, font=font, fill=color)
            return
    raise ValueError("Text is too long for the broadcast layout. Shorten the headline, byline or ticker.")


def compose_overlay(headline="", byline="", ticker="", status="None", logo=None):
    """Generate a clear-centred RGBA layer, leaving the host visible."""
    if status not in STATUSES:
        raise ValueError("Unknown broadcast indicator.")
    for label, value, maximum in (("Headline", headline, 140), ("Byline", byline, 100),
                                  ("Ticker", ticker, 180)):
        if not isinstance(value, str) or len(value) > maximum:
            raise ValueError(f"{label} must be at most {maximum} characters.")
    image = Image.new("RGBA", SIZE, (0, 0, 0, 0))
    draw = ImageDraw.Draw(image)
    if status != "None":
        draw.rounded_rectangle((64, 54, 424, 116), radius=8,
                               fill=BLUE if status == "NEWS ANALYSIS" else RED)
        _line(draw, status, (82, 57, 324, 56), 31, 22, True)
    if logo is not None:
        # Use the original artwork unchanged except for display scaling.
        mark = ImageOps.contain(logo.convert("RGBA"), (160, 160), Image.Resampling.LANCZOS)
        x, y = 1856 - mark.width, 54
        draw.rounded_rectangle((x - 12, y - 12, x + mark.width + 12, y + mark.height + 12),
                               radius=12, fill=WHITE)
        image.alpha_composite(mark, (x, y))
    headline, byline, ticker = (s.strip() for s in (headline, byline, ticker))
    if ticker:
        draw.rectangle((64, 952, 1855, 1015), fill=NAVY)
        draw.rectangle((64, 952, 253, 1015), fill=BLUE)
        _line(draw, "HEADLINES", (82, 957, 155, 52), 27, 22, True)
        _line(draw, ticker, (278, 957, 1550, 52), 34, 22)
    if headline or byline:
        bottom = 934 if ticker else 1015
        height = 144 if headline and byline else 96
        top = bottom - height
        draw.rectangle((64, top, 1855, bottom), fill=NAVY)
        draw.rectangle((64, top, 78, bottom), fill=RED)
        if headline:
            _line(draw, headline, (104, top + 8, 1720, 74 if byline else 80), 52, 28, True)
        if byline:
            _line(draw, byline, (104, top + (83 if headline else 8), 1720, 50 if headline else 80),
                  35 if headline else 48, 23, color=PALETTE["Newsroom Gray"])
    return image


def compose_frame(background, overlay):
    """Flatten the graphics over a virtual studio without changing inputs."""
    if background.size != SIZE or overlay.size != SIZE:
        raise ValueError("Both layers must be 1920 × 1080.")
    return Image.alpha_composite(background.convert("RGBA"), overlay.convert("RGBA")).convert("RGB")


def png_bytes(image):
    buffer = BytesIO()
    image.save(buffer, format="PNG")
    return buffer.getvalue()
