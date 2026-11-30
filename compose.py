#!/usr/bin/env python3
"""Compose the 1024x1024 front-page image for 29 November 2026 world news.
Photos are AI-generated news-style images (no text in them); all headlines
and captions are rendered here with real fonts so every word is exact.
Deterministic: same inputs -> same bytes. Layout tracks y dynamically so
nothing is clipped at the bottom edge.
Build-time only: assets/ (the four source photos) are not shipped in this
repository; the finished image is embedded in main.ts as base64.
"""
from PIL import Image, ImageDraw, ImageFont, ImageOps

W, H = 1024, 1024
BG = (248, 244, 236)
INK = (18, 18, 18)
RED = (158, 22, 22)
GREY = (90, 86, 78)
RULE = (18, 18, 18)

ASSETS = "assets"
SERIF_B = "/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf"
SANS = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
SANS_B = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"


def font(path, size):
    return ImageFont.truetype(path, size)


def wrap(draw, text, fnt, max_w):
    words, lines, cur = text.split(), [], ""
    for w in words:
        trial = (cur + " " + w).strip()
        if draw.textlength(trial, font=fnt) <= max_w:
            cur = trial
        else:
            if cur:
                lines.append(cur)
            cur = w
    if cur:
        lines.append(cur)
    return lines


def fit(path, w, h):
    im = Image.open(path).convert("RGB")
    return ImageOps.fit(im, (w, h), Image.LANCZOS)


def main():
    img = Image.new("RGB", (W, H), BG)
    d = ImageDraw.Draw(img)
    x0, x1 = 28, W - 28
    y = 22

    # Masthead
    d.text((W // 2, y), "THE WORLD TODAY", font=font(SERIF_B, 56), fill=INK, anchor="ma")
    y += 70
    d.text((W // 2, y), "Sunday, 29 November 2026", font=font(SANS, 24), fill=INK, anchor="ma")
    y += 36
    d.line([(x0, y), (x1, y)], fill=RULE, width=3)
    y += 12

    # Lead photo: voters queue outside a Madrid polling station
    lead = fit(f"{ASSETS}/media-generation-spain-vote-0-08025f91-8a3f-49e9-aee1-0591aaf8a77d.webp", x1 - x0, 290)
    img.paste(lead, (x0, y))
    y += 290 + 10
    f_kick = font(SANS_B, 16)
    d.text((x0, y), "SPAIN  •  MADRID", font=f_kick, fill=RED, anchor="la")
    y += 22
    d.text((x0, y), "Spain votes in record numbers", font=font(SERIF_B, 38), fill=INK, anchor="la")
    y += 48
    f_deck = font(SANS, 19)
    deck = ["Turnout highest in 40 years as Sánchez's future hangs in the balance.",
            "The far right eyes power as polls point to the end of the Sánchez era."]
    for para in deck:
        for line in wrap(d, para, f_deck, x1 - x0):
            d.text((x0, y), line, font=f_deck, fill=INK, anchor="la")
            y += 24
    y += 8
    d.line([(x0, y), (x1, y)], fill=RULE, width=2)
    y += 12

    # Three stories in a row
    stories = [
        ("media-generation-myanmar-aftermath-0-37c8c63e-65d3-41df-b214-467c9f2e7008.webp",
         "MYANMAR", "Airstrikes kill 70 civilians",
         "Air raids hit rebel-held areas; children among the dead."),
        ("media-generation-crete-rescue-0-7c4a3d40-2b74-4158-a0d0-feb9cd5a89f7.webp",
         "GREECE  •  CRETE", "2,000 migrants reach Crete",
         "About 2,000 arrive by boat since Friday; 1,000 rescued."),
        ("media-generation-ukraine-night-0-871b6107-2203-468a-946e-60b8aaf6ba30.webp",
         "UKRAINE", "Drone war rages on",
         "Moscow says it downed 1,000 drones; strikes kill at least 4."),
    ]
    col_w = (x1 - x0 - 2 * 16) // 3
    photo_h = 180
    bottoms = []
    for i, (fn, kicker, head, cap) in enumerate(stories):
        cx = x0 + i * (col_w + 16)
        ph = fit(f"{ASSETS}/{fn}", col_w, photo_h)
        img.paste(ph, (cx, y))
        cy = y + photo_h + 10
        d.text((cx, cy), kicker, font=f_kick, fill=RED, anchor="la")
        cy += 22
        f_h2 = font(SERIF_B, 20)
        for line in wrap(d, head, f_h2, col_w):
            d.text((cx, cy), line, font=f_h2, fill=INK, anchor="la")
            cy += 24
        cy += 2
        f_cap = font(SANS, 15)
        for line in wrap(d, cap, f_cap, col_w):
            d.text((cx, cy), line, font=f_cap, fill=GREY, anchor="la")
            cy += 18
        bottoms.append(cy)
    y = max(bottoms) + 14
    d.line([(x0, y), (x1, y)], fill=RULE, width=2)
    y += 12

    # Bottom strip: three short headlines
    strip = [
        ("SAUDI ARABIA", "Pakistan to send troops to Saudi Arabia"),
        ("SUDAN", "Drone strikes kill 14 in West Kordofan"),
        ("TAIWAN", "Taiwan votes to end nuclear-free policy"),
    ]
    strip_bottom = y
    for i, (kicker, head) in enumerate(strip):
        cx = x0 + i * (col_w + 16)
        d.text((cx, y), kicker, font=f_kick, fill=RED, anchor="la")
        yy = y + 22
        f_h3 = font(SERIF_B, 18)
        for line in wrap(d, head, f_h3, col_w):
            d.text((cx, yy), line, font=f_h3, fill=INK, anchor="la")
            yy += 23
        strip_bottom = max(strip_bottom, yy)
    y = strip_bottom + 10
    d.line([(x0, y), (x1, y)], fill=RULE, width=2)
    y += 10
    d.text((W // 2, y), "29 November 2026  •  The world in one image", font=font(SANS, 14), fill=GREY, anchor="ma")
    print("bottom edge used:", y + 18, "of", H)

    img.save("entry.png", format="JPEG", quality=88)
    print("saved entry.png")


if __name__ == "__main__":
    main()
