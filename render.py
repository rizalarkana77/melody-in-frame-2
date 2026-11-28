#!/usr/bin/env python3
"""Draw the Melody in Frame entry image: entry.png, 1024x1024.

The picture presents one SYMPHONY "Your Melody" section as a framed plate:
the eight-note prelude melody engraved on a treble staff, every note named
in text under the staff so the tune reads at a glance, and the Melody No
(the Prelude Pass number) stamped inside a gold seal at the foot of the
card. Drawn with PIL only -- no randomness, no network, same bytes on
every run.

Change MELODY / MELODY_NO to the notes and number on your own Your Melody
section, then re-run:  python3 render.py
"""

from pathlib import Path

from PIL import Image, ImageDraw, ImageFilter, ImageFont

# The eight notes of the prelude, as (label, staff step, sharp flag).
# Treble staff: step 0 is the bottom line (E4); each step is a half-space,
# so step 8 is the top line (F5) and step 10 sits on a ledger line above.
MELODY = [
    ("D5", 6, False),
    ("F#5", 8, True),
    ("A5", 10, False),
    ("B5", 11, False),
    ("A5", 10, False),
    ("F#5", 8, True),
    ("E5", 7, False),
    ("D5", 6, False),
]
MELODY_NO = "77"  # Prelude Pass number

SIZE = 1024
CARD = (252, 247, 235)        # warm ivory
INK = (38, 30, 44)            # plum-black ink
GOLD = (170, 134, 44)
GOLD_DEEP = (128, 99, 28)
FAINT = (112, 100, 82)        # captions
STAFF_GREY = (84, 78, 70)
WALL_TOP = (46, 18, 30)       # burgundy wall, top
WALL_BOT = (24, 10, 18)       # burgundy wall, bottom

SERIF_BOLD = "/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf"
SERIF = "/usr/share/fonts/truetype/dejavu/DejaVuSerif.ttf"
SANS_BOLD = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
SANS = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"


def fnt(path, size):
    return ImageFont.truetype(path, size)


def blend(c1, c2, t):
    return tuple(round(c1[i] + (c2[i] - c1[i]) * t) for i in range(3))


def text_c(draw, cx, y, s, font, fill, spacing=0):
    """Centred text at (cx, y); spacing adds tracking in pixels."""
    if spacing:
        widths = [draw.textlength(ch, font=font) for ch in s]
        x = cx - (sum(widths) + spacing * (len(s) - 1)) / 2
        for ch, w in zip(s, widths):
            draw.text((x, y), ch, font=font, fill=fill)
            x += w + spacing
    else:
        draw.text((cx - draw.textlength(s, font=font) / 2, y), s, font=font, fill=fill)


def head_sprite():
    """One tilted note head, drawn on a transparent tile for pasting."""
    tile = Image.new("RGBA", (72, 72), (0, 0, 0, 0))
    d = ImageDraw.Draw(tile)
    d.ellipse([21, 27, 51, 45], fill=INK + (255,))
    return tile.rotate(-16, resample=Image.BICUBIC)


def background():
    img = Image.new("RGB", (SIZE, SIZE), WALL_TOP)
    px = img.load()
    for y in range(SIZE):
        c = blend(WALL_TOP, WALL_BOT, y / (SIZE - 1))
        for x in range(SIZE):
            px[x, y] = c
    # A soft pool of light behind where the card will hang.
    halo = Image.new("L", (SIZE, SIZE), 0)
    ImageDraw.Draw(halo).ellipse([90, 70, SIZE - 90, SIZE - 70], fill=64)
    halo = halo.filter(ImageFilter.GaussianBlur(80))
    return Image.composite(Image.new("RGB", (SIZE, SIZE), (92, 52, 40)), img, halo)


def draw_card(img):
    draw = ImageDraw.Draw(img, "RGBA")
    box = [78, 84, SIZE - 78, SIZE - 84]
    draw.rectangle([box[0] + 8, box[1] + 14, box[2] + 8, box[3] + 14],
                   fill=(0, 0, 0, 120))
    draw.rectangle(box, fill=CARD)
    draw.rectangle(box, outline=GOLD, width=3)
    draw.rectangle([box[0] + 14, box[1] + 14, box[2] - 14, box[3] - 14],
                   outline=GOLD, width=1)
    # Corner ticks, like the mount of an engraved plate.
    for cx, cy in ((box[0] + 30, box[1] + 30), (box[2] - 30, box[1] + 30),
                   (box[0] + 30, box[3] - 30), (box[2] - 30, box[3] - 30)):
        draw.line([cx - 10, cy, cx + 10, cy], fill=GOLD_DEEP, width=2)
        draw.line([cx, cy - 10, cx, cy + 10], fill=GOLD_DEEP, width=2)
    return draw, box


def draw_staff(img, draw):
    left, right = 188, SIZE - 188
    gap = 18                    # distance between staff lines
    bottom = 512                # bottom line (E4)
    top = bottom - 4 * gap      # top line (F5)
    half = gap / 2              # one diatonic step

    for i in range(5):
        y = bottom - i * gap
        draw.line([left, y, right, y], fill=STAFF_GREY, width=2)

    count = len(MELODY)
    span = right - left - 120
    xs = [left + 60 + i * span / (count - 1) for i in range(count)]

    # Bar line after the fourth note; final thin-thick bar at the right.
    mid = (xs[3] + xs[4]) / 2
    draw.line([mid, top, mid, bottom], fill=STAFF_GREY, width=2)
    draw.line([right - 12, top, right - 12, bottom], fill=STAFF_GREY, width=2)
    draw.line([right - 4, top, right - 4, bottom], fill=STAFF_GREY, width=6)

    head = head_sprite()
    stem = 66
    sharp_font = fnt(SERIF_BOLD, 34)
    for (label, step, sharp), x in zip(MELODY, xs):
        y = bottom - step * half
        s = 10
        while s <= step:        # ledger lines above the staff
            ly = bottom - s * half
            draw.line([x - 26, ly, x + 26, ly], fill=STAFF_GREY, width=2)
            s += 2
        if sharp:
            draw.text((x - 44, y - 20), "#", font=sharp_font, fill=INK)
        if step > 4:            # stem down on the left for high notes
            draw.line([x - 14, y, x - 14, y + stem], fill=INK, width=3)
        else:                   # stem up on the right for low notes
            draw.line([x + 14, y, x + 14, y - stem], fill=INK, width=3)
        img.paste(head, (int(x - 36), int(y - 36)), head)
        draw = ImageDraw.Draw(img, "RGBA")

    # The notes spelled out, one name under each note head.
    names_y = bottom + 40
    for (label, _, _), x in zip(MELODY, xs):
        text_c(draw, x, names_y, label, fnt(SANS_BOLD, 28), INK)
    text_c(draw, SIZE // 2, names_y + 52, "eight notes  ·  D major",
           fnt(SERIF, 23), FAINT)
    return draw


def draw_seal(draw):
    cx, cy, r = SIZE // 2, 742, 86
    draw.ellipse([cx - r, cy - r, cx + r, cy + r], outline=GOLD, width=3)
    draw.ellipse([cx - r + 9, cy - r + 9, cx + r - 9, cy + r - 9],
                 outline=GOLD, width=1)
    text_c(draw, cx, cy - 58, "MELODY No", fnt(SANS_BOLD, 21), GOLD_DEEP, spacing=5)
    text_c(draw, cx, cy - 26, MELODY_NO, fnt(SERIF_BOLD, 72), INK)
    text_c(draw, cx, cy + 50, "Prelude Pass", fnt(SERIF, 20), FAINT)


def main():
    img = background()
    draw, _ = draw_card(img)
    cx = SIZE // 2

    text_c(draw, cx, 150, "SYMPHONY", fnt(SANS_BOLD, 36), GOLD_DEEP, spacing=12)
    text_c(draw, cx, 198, "Rhapsody No. 1  ·  Prelude", fnt(SERIF, 26), FAINT)

    dy = 254
    draw.line([cx - 220, dy, cx - 24, dy], fill=GOLD, width=2)
    draw.line([cx + 24, dy, cx + 220, dy], fill=GOLD, width=2)
    draw.polygon([(cx, dy - 9), (cx + 10, dy), (cx, dy + 9), (cx - 10, dy)],
                 fill=GOLD)

    text_c(draw, cx, 280, "Your Melody", fnt(SERIF_BOLD, 68), INK)

    draw = draw_staff(img, draw)
    draw_seal(draw)

    fy = 862
    draw.line([cx - 160, fy, cx + 160, fy], fill=GOLD, width=1)
    text_c(draw, cx, fy + 16, "Season 1  ·  Rhapsody No. 1",
           fnt(SANS, 20), FAINT, spacing=3)

    out = Path(__file__).resolve().parent / "entry.png"
    img.save(out, optimize=True)
    print(f"wrote {out} ({out.stat().st_size} bytes, {img.size[0]}x{img.size[1]})")


if __name__ == "__main__":
    main()
