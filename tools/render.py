#!/usr/bin/env python3
"""Render the news-image-20261118 entry image.

Draws a one-page newspaper front page summing up Wednesday 18 November
2026 world news, and writes it to entry.png next to the repository root.

Deterministic: fixed layout, fixed fonts, no randomness, no timestamps,
no network. Run it again and the bytes are identical.

This script runs at build time only (local machine, Pillow available).
The submitted program (main.py) only copies the finished image, using
the Python standard library alone.
"""

import os

from PIL import Image, ImageDraw, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)

W, H = 1024, 1024
PAPER = (247, 242, 231)
INK = (26, 26, 26)
NAVY = (22, 35, 63)
RED = (180, 35, 24)
BLUE = (38, 84, 124)
GRAY = (107, 100, 85)
CARD_BG = (255, 255, 255)
CARD_LINE = (201, 191, 166)
SEA = (216, 230, 239)
SEA_LINE = (157, 184, 198)
LAND = (231, 217, 184)
LAND_LINE = (185, 166, 126)

FONT_DIR = "/usr/share/fonts/truetype/dejavu"


def font(name, size):
    return ImageFont.truetype(os.path.join(FONT_DIR, name), size)


SERIF_B = lambda s: font("DejaVuSerif-Bold.ttf", s)
SANS_B = lambda s: font("DejaVuSans-Bold.ttf", s)
SANS = lambda s: font("DejaVuSans.ttf", s)


def wrap(draw, text, fnt, max_w):
    """Greedy word wrap; returns a list of lines that fit max_w."""
    words = text.split()
    lines, cur = [], ""
    for word in words:
        trial = (cur + " " + word).strip()
        if draw.textlength(trial, font=fnt) <= max_w:
            cur = trial
        else:
            if cur:
                lines.append(cur)
            cur = word
    if cur:
        lines.append(cur)
    return lines


def text_lines(draw, x, y, lines, fnt, fill, leading):
    for line in lines:
        draw.text((x, y), line, font=fnt, fill=fill)
        y += leading
    return y


def centered(draw, cx, y, text, fnt, fill):
    w = draw.textlength(text, font=fnt)
    draw.text((cx - w / 2, y), text, font=fnt, fill=fill)


# ---------------------------------------------------------------- icons
def icon_disc(draw, cx, cy, color):
    r = 17
    draw.ellipse([cx - r, cy - r, cx + r, cy + r], fill=color)


def icon_bridge(draw, cx, cy):
    # bridge: deck line + arch + two posts, white on the disc
    draw.line([cx - 11, cy + 6, cx + 11, cy + 6], fill=(255, 255, 255), width=3)
    draw.arc([cx - 11, cy - 8, cx + 11, cy + 8], start=180, end=360,
             fill=(255, 255, 255), width=3)
    draw.line([cx - 8, cy - 2, cx - 8, cy + 6], fill=(255, 255, 255), width=2)
    draw.line([cx + 8, cy - 2, cx + 8, cy + 6], fill=(255, 255, 255), width=2)


def icon_circles(draw, cx, cy):
    draw.ellipse([cx - 12, cy - 6, cx + 1, cy + 7], outline=(255, 255, 255), width=3)
    draw.ellipse([cx - 1, cy - 6, cx + 12, cy + 7], outline=(255, 255, 255), width=3)


def icon_ballot(draw, cx, cy):
    draw.rectangle([cx - 10, cy - 4, cx + 10, cy + 9], outline=(255, 255, 255), width=3)
    draw.line([cx - 5, cy - 4, cx + 5, cy - 4], fill=(255, 255, 255), width=3)
    draw.line([cx - 5, cy + 1, cx - 1, cy + 5, cx + 7, cy - 6],
              fill=(255, 255, 255), width=3)


def icon_columns(draw, cx, cy):
    draw.polygon([(cx - 12, cy - 6), (cx + 12, cy - 6), (cx, cy - 12)],
                 fill=(255, 255, 255))
    for dx in (-8, 0, 8):
        draw.line([cx + dx, cy - 3, cx + dx, cy + 8], fill=(255, 255, 255), width=3)
    draw.line([cx - 12, cy + 10, cx + 12, cy + 10], fill=(255, 255, 255), width=3)


def icon_cross(draw, cx, cy):
    draw.rectangle([cx - 3, cy - 10, cx + 3, cy + 10], fill=(255, 255, 255))
    draw.rectangle([cx - 10, cy - 3, cx + 10, cy + 3], fill=(255, 255, 255))


def icon_shield(draw, cx, cy):
    draw.polygon([(cx - 9, cy - 10), (cx + 9, cy - 10), (cx + 9, cy + 1),
                  (cx, cy + 11), (cx - 9, cy + 1)],
                 outline=(255, 255, 255), width=3)
    draw.line([cx - 4, cy, cx - 1, cy + 3, cx + 5, cy - 4],
              fill=(255, 255, 255), width=2)


def icon_plane(draw, cx, cy):
    draw.polygon([(cx - 12, cy + 2), (cx + 10, cy - 8), (cx + 12, cy - 6),
                  (cx + 1, cy + 2), (cx + 8, cy + 9), (cx + 5, cy + 9),
                  (cx - 2, cy + 5), (cx - 9, cy + 9), (cx - 11, cy + 7)],
                 fill=(255, 255, 255))


def icon_bars(draw, cx, cy):
    for i, h in enumerate((7, 12, 17)):
        x0 = cx - 11 + i * 8
        draw.rectangle([x0, cy + 9 - h, x0 + 5, cy + 9], fill=(255, 255, 255))


ICONS = {
    "bridge": icon_bridge,
    "circles": icon_circles,
    "ballot": icon_ballot,
    "columns": icon_columns,
    "cross": icon_cross,
    "shield": icon_shield,
    "plane": icon_plane,
    "bars": icon_bars,
}


# ---------------------------------------------------------------- map
def draw_gulf_map(draw, x0, y0, w, h):
    """Schematic diagram of the Persian Gulf with the three strike points."""
    draw.rounded_rectangle([x0, y0, x0 + w, y0 + h], radius=10,
                           fill=SEA, outline=SEA_LINE, width=2)
    # Iran (upper land mass)
    draw.polygon([(x0 + 150, y0), (x0 + w, y0), (x0 + w, y0 + 92),
                  (x0 + 238, y0 + 68), (x0 + 182, y0 + 96), (x0 + 150, y0 + 42)],
                 fill=LAND, outline=LAND_LINE)
    # Arabian Peninsula (lower land mass)
    draw.polygon([(x0, y0 + h), (x0, y0 + 108), (x0 + 92, y0 + 128),
                  (x0 + 152, y0 + 168), (x0 + 132, y0 + h)],
                 fill=LAND, outline=LAND_LINE)
    # labels
    draw.text((x0 + 228, y0 + 14), "IRAN", font=SANS_B(15), fill=(122, 102, 66))
    draw.text((x0 + 18, y0 + h - 26), "ARABIA", font=SANS_B(15), fill=(122, 102, 66))
    draw.text((x0 + 52, y0 + 48), "PERSIAN GULF", font=SANS_B(15), fill=(74, 104, 128))
    # strike points: (x, y, label, label_dx, label_dy)
    points = [
        (x0 + 268, y0 + 78, "QESHM", -62, -8),
        (x0 + 96, y0 + 104, "KUWAIT", 10, -8),
        (x0 + 152, y0 + 142, "BAHRAIN", 10, -6),
    ]
    for px, py, label, ldx, ldy in points:
        draw.ellipse([px - 6, py - 6, px + 6, py + 6], fill=RED,
                     outline=(255, 255, 255), width=2)
        draw.text((px + ldx, py + ldy), label, font=SANS_B(14), fill=INK)
    draw.text((x0 + 12, y0 + h - 44), "Schematic map — not to scale",
              font=SANS(12), fill=(107, 100, 85))


# ---------------------------------------------------------------- cards
def draw_card(draw, x, y, w, h, kicker, kicker_color, headline, sub, icon):
    draw.rectangle([x, y, x + w, y + h], fill=CARD_BG, outline=CARD_LINE, width=1)
    draw.rectangle([x, y, x + w, y + 5], fill=kicker_color)
    draw.text((x + 14, y + 16), kicker, font=SANS_B(15), fill=kicker_color)
    if icon:
        icon_disc(draw, x + w - 30, y + 30, kicker_color)
        ICONS[icon](draw, x + w - 30, y + 30)
    hl = wrap(draw, headline, SANS_B(23), w - 28)
    text_lines(draw, x + 14, y + 44, hl[:2], SANS_B(23), NAVY, 28)
    sl = wrap(draw, sub, SANS(16), w - 28)
    text_lines(draw, x + 14, y + 44 + len(hl[:2]) * 28 + 8, sl[:2], SANS(16),
               (74, 74, 74), 21)


def render(out_path):
    img = Image.new("RGB", (W, H), PAPER)
    d = ImageDraw.Draw(img)

    # outer double frame
    d.rectangle([14, 14, W - 14, H - 14], outline=NAVY, width=3)
    d.rectangle([22, 22, W - 22, H - 22], outline=NAVY, width=1)

    # masthead
    centered(d, W // 2, 40, "THE WORLD IN ONE DAY", SERIF_B(58), NAVY)
    d.line([30, 122, W - 30, 122], fill=NAVY, width=2)
    d.text((30, 132), "WEDNESDAY, 18 NOVEMBER 2026", font=SANS_B(18), fill=NAVY)
    right = "ONE DAY · ONE IMAGE"
    d.text((W - 30 - d.textlength(right, font=SANS_B(18)), 132), right,
           font=SANS_B(18), fill=RED)

    # ---- lead story
    ly, lh = 168, 262
    d.rectangle([30, ly, W - 30, ly + lh], fill=CARD_BG, outline=CARD_LINE, width=1)
    d.text((52, ly + 18), "THE GULF · WAR ESCALATES", font=SANS_B(19), fill=RED)
    hl = wrap(d, "U.S. strikes Qeshm Island; Iran hits back at bases in Kuwait and Bahrain",
              SANS_B(36), 590)
    text_lines(d, 52, ly + 48, hl, SANS_B(36), NAVY, 43)
    sub = wrap(d, "Washington struck the Iranian island of Qeshm. Tehran answered "
                  "with strikes on American bases in Kuwait and Bahrain, spreading "
                  "the confrontation across the Gulf.",
               SANS(19), 590)
    text_lines(d, 52, ly + 48 + len(hl) * 43 + 12, sub, SANS(19), (52, 52, 52), 24)
    draw_gulf_map(d, 664, ly + 18, 308, lh - 36)

    # divider
    d.line([30, 448, W - 30, 448], fill=NAVY, width=2)

    # ---- story grid 3 x 2
    cards = [
        ("UKRAINE", NAVY, "Kerch Bridge hit again",
         "Ukraine strikes the Crimea link once more.", "bridge"),
        ("CHINA · RUSSIA", RED, "Xi and Putin meet in Shenzhen",
         "Ahead of a trilateral summit with Trump.", "circles"),
        ("UNITED STATES", NAVY, "Democrats take the Senate, 56–44",
         "Peltola wins in Alaska.", "ballot"),
        ("ISRAEL", BLUE, "Knesset elects Matan Kahana speaker",
         "Parliament picks a new speaker.", "columns"),
        ("HEALTH · AFRICA", RED, "Ebola in DR Congo tops 11,000 cases",
         "The outbreak keeps growing.", "cross"),
        ("UNITED STATES", NAVY, "America loses measles-free status",
         "Elimination status is gone.", "shield"),
    ]
    cw, ch, gx, gy = 308, 180, 20, 14
    for i, (kick, color, head, sub, icon) in enumerate(cards):
        cx = 30 + (i % 3) * (cw + gx)
        cy = 466 + (i // 3) * (ch + gy)
        draw_card(d, cx, cy, cw, ch, kick, color, head, sub, icon)

    # ---- bottom band: two stories
    by, bh = 856, 106
    for bx, kick, color, head, sub, icon in [
        (30, "RUSSIA", NAVY, "Military jet crashes in Siberia",
         "19 people killed.", "plane"),
        (522, "BUSINESS", RED, "Nvidia posts a record quarter",
         "Revenue of $115.8 billion.", "bars"),
    ]:
        d.rectangle([bx, by, bx + 472, by + bh], fill=CARD_BG, outline=CARD_LINE, width=1)
        d.rectangle([bx, by, bx + 472, by + 5], fill=color)
        d.text((bx + 14, by + 16), kick, font=SANS_B(15), fill=color)
        icon_disc(d, bx + 472 - 30, by + 30, color)
        ICONS[icon](d, bx + 472 - 30, by + 30)
        d.text((bx + 14, by + 42), head, font=SANS_B(23), fill=NAVY)
        d.text((bx + 14, by + 74), sub, font=SANS(16), fill=(74, 74, 74))

    # footer
    d.line([30, 978, W - 30, 978], fill=NAVY, width=1)
    centered(d, W // 2, 986, "ALL EVENTS FROM WEDNESDAY, 18 NOVEMBER 2026",
             SANS_B(13), GRAY)

    img.save(out_path, format="PNG", optimize=True)
    return out_path


if __name__ == "__main__":
    out = os.path.join(ROOT, "entry.png")
    render(out)
    print("wrote", out, os.path.getsize(out), "bytes")
