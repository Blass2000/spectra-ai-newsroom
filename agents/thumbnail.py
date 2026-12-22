"""Local 1280 x 720 TTP thumbnail composition."""
from PIL import Image, ImageDraw, ImageOps
from agents.director import _font, NAVY, RED, BLUE, WHITE

SIZE = (1280, 720)
STYLES = ("Signature blue", "Breaking red", "Light editorial")


def _wrap(draw, text, font, width):
    lines, line = [], ""
    for word in text.split():
        candidate = f"{line} {word}".strip()
        if draw.textlength(candidate, font=font) <= width:
            line = candidate
        elif line and draw.textlength(word, font=font) <= width:
            lines.append(line)
            line = word
        else:
            return []
    if line:
        lines.append(line)
    return lines


def compose_thumbnail(headline, background=None, logo=None, style=STYLES[0], label="TELL THE PEOPLE MEDIA"):
    if not isinstance(headline, str) or not headline.strip() or len(headline) > 110:
        raise ValueError("Enter a headline of 1–110 characters.")
    if style not in STYLES:
        raise ValueError("Unknown thumbnail style.")
    if not isinstance(label, str) or len(label) > 32:
        raise ValueError("Label must be at most 32 characters.")
    light = style == "Light editorial"
    accent = RED if style == "Breaking red" else BLUE
    base = Image.new("RGB", SIZE, "#e8edf4" if light else NAVY)
    if background is not None:
        base = ImageOps.fit(background.convert("RGB"), SIZE, Image.Resampling.LANCZOS)
    # A readable text panel preserves the right side for a supplied photo or set.
    draw = ImageDraw.Draw(base)
    panel = "#ffffff" if light else NAVY
    draw.rectangle((0, 0, 790, 719), fill=panel)
    draw.rectangle((0, 0, 18, 719), fill=accent)
    draw.rectangle((54, 116, 202, 124), fill=RED)
    ink = NAVY if light else WHITE
    if label.strip():
        label_font = _font(24, True)
        if draw.textlength(label, font=label_font) > 680:
            raise ValueError("Shorten the thumbnail label.")
        draw.text((54, 70), label, font=label_font, fill=ink)
    for size in range(92, 35, -2):
        font = _font(size, True)
        lines = _wrap(draw, headline, font, 680)
        if not lines or len(lines) > 5:
            continue
        boxes = [draw.textbbox((0, 0), line, font=font) for line in lines]
        height = sum(b[3] - b[1] for b in boxes) + (len(lines)-1)*14
        if height <= 420:
            y = 166 + (420-height)//2
            for line, (left, top, right, bottom) in zip(lines, boxes):
                draw.text((54-left, y-top), line, font=font, fill=ink)
                y += bottom-top+14
            break
    else:
        raise ValueError("Headline does not fit. Shorten it for an effective thumbnail.")
    draw.rectangle((0, 698, 1279, 719), fill=accent)
    if logo is not None:
        mark = ImageOps.contain(logo.convert("RGBA"), (118, 118), Image.Resampling.LANCZOS)
        x, y = 1224-mark.width, 48
        draw.rounded_rectangle((x-10, y-10, x+mark.width+10, y+mark.height+10), radius=10, fill=WHITE)
        base.paste(mark, (x, y), mark)
    return base
