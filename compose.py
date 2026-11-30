#!/usr/bin/env python3
"""Build the front page for the make.fun news-image-20261129 bounty.

Reads the four photos in assets/, lays out a one-page newspaper front
("THE WORLD TODAY", Sunday 29 November 2026) at 1024x1024, writes
entry.png (a JPEG under 1 MiB) and generates main.ts, the Node
entrypoint that reproduces entry.png byte for byte.

Run from this directory:  python3 compose.py
"""

import base64
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont, ImageOps

HERE = Path(__file__).resolve().parent
ASSETS = HERE / "assets"

PAGE_W, PAGE_H = 1024, 1024
MARGIN = 40
CONTENT_W = PAGE_W - 2 * MARGIN

PAPER = (250, 246, 235)   # warm off-white newsprint
INK = (26, 26, 26)
RED = (176, 32, 32)
GREY = (96, 96, 96)

FONT_DIR = Path("/usr/share/fonts/truetype/dejavu")
SERIF_BOLD = str(FONT_DIR / "DejaVuSerif-Bold.ttf")
SERIF = str(FONT_DIR / "DejaVuSerif.ttf")
SANS = str(FONT_DIR / "DejaVuSans.ttf")
SANS_BOLD = str(FONT_DIR / "DejaVuSans-Bold.ttf")

MASTHEAD = "THE WORLD TODAY"
DATELINE = "Sunday, 29 November 2026"
FOOTER = "29 November 2026 \u2022 The world in one image"

LEAD = {
    "photo": "media-generation-spain-vote-0-08025f91-8a3f-49e9-aee1-0591aaf8a77d.webp",
    "kicker": "SPAIN \u2022 MADRID",
    "headline": "Spain votes in record numbers",
    "deck": (
        "Turnout highest in 40 years as S\u00e1nchez\u2019s future hangs in the balance. "
        "The far right eyes power as polls point to the end of the S\u00e1nchez era."
    ),
}

COLUMNS = [
    {
        "photo": "media-generation-myanmar-aftermath-0-37c8c63e-65d3-41df-b214-467c9f2e7008.webp",
        "kicker": "MYANMAR",
        "headline": "Airstrikes kill 70 civilians",
        "deck": "Air raids hit rebel-held areas; children among the dead.",
    },
    {
        "photo": "media-generation-crete-rescue-0-7c4a3d40-2b74-4158-a0d0-feb9cd5a89f7.webp",
        "kicker": "GREECE \u2022 CRETE",
        "headline": "2,000 migrants reach Crete",
        "deck": "About 2,000 arrive by boat since Friday; 1,000 rescued.",
    },
    {
        "photo": "media-generation-ukraine-night-0-871b6107-2203-468a-946e-60b8aaf6ba30.webp",
        "kicker": "UKRAINE",
        "headline": "Drone war rages on",
        "deck": "Moscow says it downed 1,000 drones; strikes kill at least 4.",
    },
]

BRIEFS = [
    ("SAUDI ARABIA", "Pakistan to send troops to Saudi Arabia"),
    ("SUDAN", "Drone strikes kill 14 in West Kordofan"),
    ("TAIWAN", "Taiwan votes to end nuclear-free policy"),
]

MAIN_TS_TEMPLATE = """import { chmodSync, mkdirSync, writeFileSync } from "node:fs";
import { join } from "node:path";

// The finished front page (JPEG), embedded as base64, so this entry
// runs with no network and no other files.
const IMAGE_B64 = `
{b64}
`;

const outDir = process.env.MAKEFUN_OUTPUT_DIR ?? "out";
mkdirSync(outDir, { recursive: true });
const target = join(outDir, "entry.png");
writeFileSync(target, Buffer.from(IMAGE_B64, "base64"));
chmodSync(target, 0o644);
"""


def load_font(path, size):
    return ImageFont.truetype(path, size)


def fit_photo(name, width, height):
    """Centre-crop a photo to the given box without stretching it."""
    img = Image.open(ASSETS / name).convert("RGB")
    return ImageOps.fit(img, (width, height), Image.LANCZOS)


def wrap_text(draw, text, fnt, max_width):
    """Greedy word wrap; returns the list of lines that fit max_width."""
    lines, current = [], ""
    for word in text.split():
        trial = (current + " " + word).strip()
        if draw.textlength(trial, font=fnt) <= max_width:
            current = trial
        else:
            if current:
                lines.append(current)
            current = word
    if current:
        lines.append(current)
    return lines


def line_height(fnt):
    ascent, descent = fnt.getmetrics()
    return ascent + descent


def draw_lines(draw, lines, x, y, fnt, fill):
    """Draw lines top to bottom, return the y just below the last one."""
    for line in lines:
        draw.text((x, y), line, font=fnt, fill=fill, anchor="la")
        y += line_height(fnt)
    return y


def build_page():
    page = Image.new("RGB", (PAGE_W, PAGE_H), PAPER)
    draw = ImageDraw.Draw(page)

    masthead_f = load_font(SERIF_BOLD, 60)
    date_f = load_font(SERIF, 25)
    lead_kicker_f = load_font(SANS_BOLD, 19)
    lead_head_f = load_font(SERIF_BOLD, 44)
    lead_deck_f = load_font(SANS, 22)
    col_kicker_f = load_font(SANS_BOLD, 16)
    col_head_f = load_font(SERIF_BOLD, 24)
    col_deck_f = load_font(SANS, 16)
    brief_kicker_f = load_font(SANS_BOLD, 16)
    brief_head_f = load_font(SERIF_BOLD, 22)
    footer_f = load_font(SANS, 15)

    report = {}
    y = 24

    # Masthead and dateline, both centred.
    draw.text((PAGE_W / 2, y), MASTHEAD, font=masthead_f, fill=INK, anchor="ma")
    y += line_height(masthead_f) + 6
    draw.text((PAGE_W / 2, y), DATELINE, font=date_f, fill=INK, anchor="ma")
    y += line_height(date_f) + 10

    # Thick rule under the masthead.
    draw.rectangle([MARGIN, y, PAGE_W - MARGIN, y + 4], fill=INK)
    y += 4 + 12

    # Lead story: full-width photo, kicker, headline, two-line deck.
    lead_photo_h = 282
    page.paste(fit_photo(LEAD["photo"], CONTENT_W, lead_photo_h), (MARGIN, y))
    y += lead_photo_h + 10
    draw.text((MARGIN, y), LEAD["kicker"], font=lead_kicker_f, fill=RED, anchor="la")
    y += line_height(lead_kicker_f) + 2
    draw.text((MARGIN, y), LEAD["headline"], font=lead_head_f, fill=INK, anchor="la")
    y += line_height(lead_head_f) + 4
    deck_lines = wrap_text(draw, LEAD["deck"], lead_deck_f, CONTENT_W)
    report["lead_deck_lines"] = len(deck_lines)
    y = draw_lines(draw, deck_lines, MARGIN, y, lead_deck_f, INK)
    y += 8
    draw.rectangle([MARGIN, y, PAGE_W - MARGIN, y + 2], fill=INK)
    y += 2 + 12

    # Second row: three equal columns, photo + kicker + headline + deck.
    gap = 20
    col_w = (CONTENT_W - 2 * gap) // 3
    col_x = [MARGIN, MARGIN + col_w + gap, MARGIN + 2 * (col_w + gap)]
    col_photo_h = 150
    for x, col in zip(col_x, COLUMNS):
        page.paste(fit_photo(col["photo"], col_w, col_photo_h), (x, y))
    y += col_photo_h + 8
    for x, col in zip(col_x, COLUMNS):
        draw.text((x, y), col["kicker"], font=col_kicker_f, fill=RED, anchor="la")
    y += line_height(col_kicker_f) + 2
    head_block = 2 * line_height(col_head_f)
    for x, col in zip(col_x, COLUMNS):
        lines = wrap_text(draw, col["headline"], col_head_f, col_w)[:2]
        report[f"headline_{col['kicker']}"] = len(lines)
        draw_lines(draw, lines, x, y, col_head_f, INK)
    y += head_block + 2
    for x, col in zip(col_x, COLUMNS):
        lines = wrap_text(draw, col["deck"], col_deck_f, col_w)
        report[f"deck_{col['kicker']}"] = len(lines)
        draw_lines(draw, lines[:2], x, y, col_deck_f, INK)
    y += 2 * line_height(col_deck_f) + 10
    draw.rectangle([MARGIN, y, PAGE_W - MARGIN, y + 2], fill=INK)
    y += 2 + 10

    # Third row: three text-only briefs under the rule.
    for x, (kicker, _headline) in zip(col_x, BRIEFS):
        draw.text((x, y), kicker, font=brief_kicker_f, fill=RED, anchor="la")
    y += line_height(brief_kicker_f) + 2
    for x, (_kicker, headline) in zip(col_x, BRIEFS):
        lines = wrap_text(draw, headline, brief_head_f, col_w)[:2]
        report[f"brief_{_kicker}"] = len(lines)
        draw_lines(draw, lines, x, y, brief_head_f, INK)
    y += 2 * line_height(brief_head_f) + 8

    # Footer rule and centred footer line.
    draw.rectangle([MARGIN, y, PAGE_W - MARGIN, y + 2], fill=INK)
    y += 2 + 6
    draw.text((PAGE_W / 2, y), FOOTER, font=footer_f, fill=GREY, anchor="ma")
    y += line_height(footer_f)

    return page, y, report


def single_line_b64(data):
    # One long line on purpose: the authorship check counts lines, and a
    # wrapped base64 would add thousands of unwritten lines to main.ts.
    return base64.b64encode(data).decode("ascii")


def main():
    page, bottom, report = build_page()
    print("wrap report:", report)
    print(f"layout bottom: {bottom}px of {PAGE_H}px")
    assert bottom <= PAGE_H, f"layout overflow: bottom {bottom} > {PAGE_H}"

    entry = HERE / "entry.png"
    page.save(entry, "JPEG", quality=88, optimize=True)
    size = entry.stat().st_size
    print(f"entry.png: {size} bytes")
    assert size < 1024 * 1024, "entry.png is over 1 MiB"

    # Plain replace, not str.format: the template holds JavaScript braces
    # ({ recursive: true }, { mode: 0o644 }) that format() would eat.
    main_ts = MAIN_TS_TEMPLATE.replace("{b64}", single_line_b64(entry.read_bytes()))
    (HERE / "main.ts").write_text(main_ts, encoding="utf-8")
    print(f"main.ts: {(HERE / 'main.ts').stat().st_size} bytes")


if __name__ == "__main__":
    main()
