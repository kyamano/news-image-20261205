#!/usr/bin/env python3
"""The World in One Day -- Saturday 5 December 2026.

make.fun bounty news-image-20261205: sum up 5 December 2026 world news
in a single 1024x1024 image.

Pure Python 3.13 standard library: no third-party packages, no network.
The PNG is encoded by hand (zlib + struct) and every letter is rendered
with an embedded 5x7 bitmap font drawn as scaled blocks, so the program
runs anywhere Python 3.13 runs and produces byte-identical output on
every run.

Output location priority:
  1. $MAKEFUN_OUTPUT_DIR (when set)
  2. /output (when it exists)
  3. the directory containing this script

Run:  python3 main.py
"""

import math
import os
import struct
import sys
import zlib
from pathlib import Path

WIDTH, HEIGHT = 1024, 1024

# --- palette ---------------------------------------------------------------
PAPER = (246, 241, 231)   # warm newsprint
NAVY = (18, 38, 63)       # masthead / headlines
GOLD = (198, 160, 72)     # rules, bullets, globe
INK = (28, 28, 28)        # body text
MUTED = (96, 90, 78)      # footer text
RULE = (208, 198, 172)    # hairlines
WHITE = (255, 255, 255)

# --- 5x7 bitmap font -------------------------------------------------------
# Each glyph is 7 rows of 5 cells; '#' is ink, '.' is blank.
FONT = {
    " ": (".....", ".....", ".....", ".....", ".....", ".....", "....."),
    "!": ("..#..", "..#..", "..#..", "..#..", "..#..", ".....", "..#.."),
    '"': (".#.#.", ".#.#.", ".#.#.", ".....", ".....", ".....", "....."),
    "$": ("..#..", ".####", "#.#..", ".###.", "..#.#", "####.", "..#.."),
    "%": ("#...#", "#..#.", "...#.", "..#..", ".#...", "#..#.", "#...#"),
    "&": (".##..", "#..#.", "#.#..", ".#...", "#.#.#", "#..#.", ".##.#"),
    "'": ("..#..", "..#..", ".#...", ".....", ".....", ".....", "....."),
    "(": ("...##", "..#..", ".#...", ".#...", ".#...", "..#..", "...##"),
    ")": ("##...", "..#..", "...#.", "...#.", "...#.", "..#..", "##..."),
    "+": (".....", "..#..", "..#..", "#####", "..#..", "..#..", "....."),
    ",": (".....", ".....", ".....", ".....", ".##..", ".##..", ".#..."),
    "-": (".....", ".....", ".....", "#####", ".....", ".....", "....."),
    ".": (".....", ".....", ".....", ".....", ".....", ".##..", ".##.."),
    "/": ("....#", "....#", "...#.", "..#..", ".#...", "#....", "#...."),
    "0": (".###.", "#...#", "#..##", "#.#.#", "##..#", "#...#", ".###."),
    "1": ("..#..", ".##..", "..#..", "..#..", "..#..", "..#..", ".###."),
    "2": (".###.", "#...#", "....#", "...#.", "..#..", ".#...", "#####"),
    "3": ("####.", "....#", "....#", ".###.", "....#", "....#", "####."),
    "4": ("...#.", "..##.", ".#.#.", "#..#.", "#####", "...#.", "...#."),
    "5": ("#####", "#....", "####.", "....#", "....#", "#...#", ".###."),
    "6": (".###.", "#....", "#....", "####.", "#...#", "#...#", ".###."),
    "7": ("#####", "....#", "...#.", "..#..", "..#..", "..#..", "..#.."),
    "8": (".###.", "#...#", "#...#", ".###.", "#...#", "#...#", ".###."),
    "9": (".###.", "#...#", "#...#", ".####", "....#", "....#", ".###."),
    ":": (".....", ".##..", ".##..", ".....", ".##..", ".##..", "....."),
    ";": (".....", ".##..", ".##..", ".....", ".##..", ".##..", ".#..."),
    "=": (".....", ".....", "#####", ".....", "#####", ".....", "....."),
    "?": (".###.", "#...#", "....#", "...#.", "..#..", ".....", "..#.."),
    "A": (".###.", "#...#", "#...#", "#####", "#...#", "#...#", "#...#"),
    "B": ("####.", "#...#", "#...#", "####.", "#...#", "#...#", "####."),
    "C": (".####", "#....", "#....", "#....", "#....", "#....", ".####"),
    "D": ("####.", "#...#", "#...#", "#...#", "#...#", "#...#", "####."),
    "E": ("#####", "#....", "#....", "####.", "#....", "#....", "#####"),
    "F": ("#####", "#....", "#....", "####.", "#....", "#....", "#...."),
    "G": (".####", "#....", "#....", "#.###", "#...#", "#...#", ".###."),
    "H": ("#...#", "#...#", "#...#", "#####", "#...#", "#...#", "#...#"),
    "I": ("#####", "..#..", "..#..", "..#..", "..#..", "..#..", "#####"),
    "J": ("..###", "...#.", "...#.", "...#.", "...#.", "#..#.", ".##.."),
    "K": ("#...#", "#..#.", "#.#..", "##...", "#.#..", "#..#.", "#...#"),
    "L": ("#....", "#....", "#....", "#....", "#....", "#....", "#####"),
    "M": ("#...#", "##.##", "#.#.#", "#.#.#", "#...#", "#...#", "#...#"),
    "N": ("#...#", "##..#", "#.#.#", "#..##", "#...#", "#...#", "#...#"),
    "O": (".###.", "#...#", "#...#", "#...#", "#...#", "#...#", ".###."),
    "P": ("####.", "#...#", "#...#", "####.", "#....", "#....", "#...."),
    "Q": (".###.", "#...#", "#...#", "#...#", "#.#.#", "#..#.", ".##.#"),
    "R": ("####.", "#...#", "#...#", "####.", "#.#..", "#..#.", "#...#"),
    "S": (".####", "#....", "#....", ".###.", "....#", "....#", "####."),
    "T": ("#####", "..#..", "..#..", "..#..", "..#..", "..#..", "..#.."),
    "U": ("#...#", "#...#", "#...#", "#...#", "#...#", "#...#", ".###."),
    "V": ("#...#", "#...#", "#...#", "#...#", "#...#", ".#.#.", "..#.."),
    "W": ("#...#", "#...#", "#...#", "#.#.#", "#.#.#", "##.##", "#...#"),
    "X": ("#...#", "#...#", ".#.#.", "..#..", ".#.#.", "#...#", "#...#"),
    "Y": ("#...#", "#...#", ".#.#.", "..#..", "..#..", "..#..", "..#.."),
    "Z": ("#####", "....#", "...#.", "..#..", ".#...", "#....", "#####"),
    "a": (".....", ".....", ".###.", "....#", ".####", "#...#", ".###."),
    "b": ("#....", "#....", "####.", "#...#", "#...#", "#...#", "####."),
    "c": (".....", ".....", ".####", "#....", "#....", "#....", ".####"),
    "d": ("....#", "....#", ".####", "#...#", "#...#", "#...#", ".####"),
    "e": (".....", ".....", ".###.", "#...#", "#####", "#....", ".###."),
    "f": ("..##.", ".#..#", ".#...", "####.", ".#...", ".#...", ".#..."),
    "g": (".....", ".....", ".###.", "#...#", ".###.", "....#", ".###."),
    "h": ("#....", "#....", "####.", "#...#", "#...#", "#...#", "#...#"),
    "i": ("..#..", ".....", ".##..", "..#..", "..#..", "..#..", ".###."),
    "j": ("..#..", ".....", ".##..", "..#..", "..#..", "..#..", "##..."),
    "k": ("#....", "#....", "#.#..", "#.#..", "##...", "#.#..", "#..#."),
    "l": (".##..", "..#..", "..#..", "..#..", "..#..", "..#..", ".###."),
    "m": (".....", ".....", "##.#.", "#.#.#", "#.#.#", "#.#.#", "#.#.#"),
    "n": (".....", ".....", "####.", "#...#", "#...#", "#...#", "#...#"),
    "o": (".....", ".....", ".###.", "#...#", "#...#", "#...#", ".###."),
    "p": (".....", ".....", "####.", "#...#", "####.", "#....", "#...."),
    "q": (".....", ".....", ".###.", "#...#", ".###.", "....#", "....#"),
    "r": (".....", ".....", "#.##.", "##..#", "#....", "#....", "#...."),
    "s": (".....", ".....", ".####", "#....", ".###.", "....#", "####."),
    "t": (".#...", ".#...", "####.", ".#...", ".#...", ".#...", "..##."),
    "u": (".....", ".....", "#...#", "#...#", "#...#", "#..##", ".##.#"),
    "v": (".....", ".....", "#...#", "#...#", "#...#", ".#.#.", "..#.."),
    "w": (".....", ".....", "#...#", "#.#.#", "#.#.#", "#.#.#", ".#.#."),
    "x": (".....", ".....", "#...#", ".#.#.", "..#..", ".#.#.", "#...#"),
    "y": (".....", ".....", "#...#", "#...#", ".####", "....#", ".###."),
    "z": (".....", ".....", "#####", "...#.", "..#..", ".#...", "#####"),
}

for _ch, _rows in FONT.items():
    assert len(_rows) == 7 and all(len(_r) == 5 for _r in _rows), _ch


def text_width(text, scale):
    """Pixel width of text at the given scale (advance 6 cells per char)."""
    if not text:
        return 0
    return len(text) * 6 * scale - scale


def wrap_text(text, max_chars):
    """Greedy word wrap to lines of at most max_chars characters."""
    lines, current = [], ""
    for word in text.split(" "):
        trial = word if not current else current + " " + word
        if len(trial) <= max_chars:
            current = trial
        else:
            if current:
                lines.append(current)
            current = word
    if current:
        lines.append(current)
    return lines


# --- canvas ----------------------------------------------------------------
class Canvas:
    def __init__(self, width, height, background):
        self.width = width
        self.height = height
        self.pixels = bytearray(width * height * 3)
        self.fill_rect(0, 0, width, height, background)

    def _offset(self, x, y):
        return (y * self.width + x) * 3

    def set_px(self, x, y, color):
        if 0 <= x < self.width and 0 <= y < self.height:
            off = self._offset(x, y)
            self.pixels[off:off + 3] = bytes(color)

    def fill_rect(self, x, y, w, h, color):
        x0, y0 = max(0, x), max(0, y)
        x1, y1 = min(self.width, x + w), min(self.height, y + h)
        row = bytes(color) * (x1 - x0)
        for yy in range(y0, y1):
            off = self._offset(x0, yy)
            self.pixels[off:off + len(row)] = row

    def hline(self, x, y, w, color):
        self.fill_rect(x, y, w, 1, color)

    def filled_circle(self, cx, cy, r, color):
        for dy in range(-r, r + 1):
            dx = math.isqrt(r * r - dy * dy)
            self.fill_rect(cx - dx, cy + dy, 2 * dx + 1, 1, color)

    def ellipse_points(self, cx, cy, rx, ry, color):
        for deg in range(0, 360, 2):
            rad = math.radians(deg)
            x = int(round(cx + rx * math.cos(rad)))
            y = int(round(cy + ry * math.sin(rad)))
            self.fill_rect(x, y, 2, 2, color)

    def draw_text(self, x, y, text, scale, color):
        for ch in text:
            glyph = FONT.get(ch)
            if glyph is None:
                raise ValueError("character not in font: %r" % ch)
            for row_i, row in enumerate(glyph):
                for col_i, cell in enumerate(row):
                    if cell == "#":
                        self.fill_rect(
                            x + col_i * scale, y + row_i * scale,
                            scale, scale, color,
                        )
            x += 6 * scale

    def draw_text_centered(self, x_center, y, text, scale, color):
        self.draw_text(x_center - text_width(text, scale) // 2, y, text,
                       scale, color)


# --- content: 27 stories from Saturday 5 December 2026 --------------------
TITLE = "THE WORLD IN ONE DAY"
SUBTITLE = "SATURDAY 5 DECEMBER 2026 - 27 STORIES"

# 10 lead stories: (headline, one-line summary)
LEAD = [
    ("UKRAINE UNDER FIRE",
     "Overnight barrage kills at least 12; Kyiv and a dam at Kaniv hit."),
    ("REKO DIQ SIEGE ENDS",
     "Eight hostages killed as forces end the attack; all seven gunmen dead."),
    ("FORT HOOD SHOOTER EXECUTED",
     "Hasan dies by firing squad, the US military's first execution since 1961."),
    ("CHINA SAMPLES ASTEROID",
     "Tianwen-2 samples Kamo'oalewa; China is the 3rd nation to do so."),
    ("GAMBIA VOTES",
     "President Barrow seeks a third term as 1.14m voters go to the polls."),
    ("HEGSETH: $1.5 TRILLION",
     "Defence chief tells Congress the record budget is the 'bare minimum'."),
    ("MI6 WARNS ON AI",
     "Chief Blaise Metreweli warns of 'potentially catastrophic' AI risks."),
    ("SAUDI-HOUTHI ESCALATION",
     "Missile hits a Saudi port pier; coalition launches a 'decisive' response."),
    ("GAZA CAMPS FLOOD",
     "Heavy rain floods 12 displacement camps, leaving 4,000+ exposed."),
    ("UN FLOATS HORMUZ DEAL",
     "Guterres: reopen the strait in exchange for capped Iranian enrichment."),
]

# 17 briefs, each wrapped to at most two lines of 37 characters
BRIEFS = [
    "South Sudan voter sign-up closes: 2.86m registered for Feb 2027 vote.",
    "Hezbollah chief launches 'defend our existence' campaign in Beirut.",
    "India's finance minister confident of a 4.3% deficit target for FY27.",
    "Man Utd beat Coventry 3-1 after fans delay kick-off by 95 minutes.",
    "Iran claims 5 tankers hit in the Strait of Hormuz; unverified.",
    "F1: Isack Hadjar takes maiden pole for the Abu Dhabi finale.",
    "Greece takes its tax portal offline after a cyberattack.",
    "Ghana 7-0, South Africa 3-0: closer to the 2027 Women's World Cup.",
    "Raphael Haaser wins his first World Cup super-G at Beaver Creek.",
    "Ligue 1: Le Havre win their first game of the season at Lens.",
    "AfD to seek its first state premier vote in Saxony-Anhalt on Tuesday.",
    "Belgium PM calls coalition talks for Monday to save the budget.",
    "F-16: Iran claims friendly fire downed Friday's jet; US probing.",
    "Inter fight back from 4-1 down to draw 4-4 at Frosinone.",
    "Marchand and Douglass smash world records in the Beijing pool.",
    "France to halve tourist visas for Russians in 2027.",
    "Beddau street shares GBP 1m in the Postcode Lottery Millionaire Street.",
]

FOOTER = "EVERY STORY VERIFIED IN TWO OR MORE OUTLETS."

# --- layout ------------------------------------------------------------------
MARGIN = 40
HEADER_H = 120
LEAD_ROW_H = 48
BRIEF_ROW_H = 32
BRIEF_MAX_CHARS = 37


def draw_globe(canvas, cx, cy, r):
    """Simple gold globe: ring, meridian and equator ellipses."""
    canvas.filled_circle(cx, cy, r, GOLD)
    canvas.filled_circle(cx, cy, r - 2, NAVY)
    canvas.ellipse_points(cx, cy, r // 2, r - 2, GOLD)
    canvas.ellipse_points(cx, cy, r - 2, r // 3, GOLD)
    canvas.hline(cx - r + 2, cy, 2 * r - 4, GOLD)


def build_image():
    cv = Canvas(WIDTH, HEIGHT, PAPER)

    # masthead
    cv.fill_rect(0, 0, WIDTH, HEADER_H, NAVY)
    cv.fill_rect(0, HEADER_H, WIDTH, 3, GOLD)
    cv.draw_text(MARGIN, 26, TITLE, 5, WHITE)
    cv.draw_text(MARGIN, 76, SUBTITLE, 3, GOLD)
    draw_globe(cv, 918, 60, 36)

    # lead stories
    y = 138
    cv.draw_text(MARGIN, y, "THE DAY'S LEAD STORIES", 2, NAVY)
    cv.fill_rect(MARGIN, y + 20, WIDTH - 2 * MARGIN, 2, GOLD)
    y = 168
    for index, (headline, summary) in enumerate(LEAD, start=1):
        if text_width(headline, 3) > WIDTH - 80 - MARGIN:
            raise ValueError("headline too long: %r" % headline)
        if text_width(summary, 2) > WIDTH - 80 - MARGIN:
            raise ValueError("summary too long: %r" % summary)
        cv.filled_circle(56, y + 24, 15, NAVY)
        cv.draw_text_centered(56, y + 17, str(index), 2, WHITE)
        cv.draw_text(80, y + 2, headline, 3, NAVY)
        cv.draw_text(80, y + 27, summary, 2, INK)
        cv.hline(MARGIN, y + LEAD_ROW_H - 1, WIDTH - 2 * MARGIN, RULE)
        y += LEAD_ROW_H
    lead_end = y

    # briefs, two columns
    y = lead_end + 18
    cv.draw_text(MARGIN, y, "ALSO TODAY - IN BRIEF", 2, NAVY)
    cv.fill_rect(MARGIN, y + 20, WIDTH - 2 * MARGIN, 2, GOLD)
    y += 46
    columns = [(MARGIN, 500), (524, WIDTH - MARGIN)]
    left = BRIEFS[:9]
    right = BRIEFS[9:]
    for col_x, _col_end in columns:
        items = left if col_x == MARGIN else right
        row_y = y
        for item in items:
            lines = wrap_text(item, BRIEF_MAX_CHARS)
            if len(lines) > 2:
                raise ValueError("brief wraps to %d lines: %r" % (len(lines), item))
            cv.fill_rect(col_x, row_y + 4, 6, 6, GOLD)
            for line_i, line in enumerate(lines):
                cv.draw_text(col_x + 14, row_y + line_i * 15, line, 2, INK)
            row_y += BRIEF_ROW_H
    y += max(len(left), len(right)) * BRIEF_ROW_H

    # footer
    cv.draw_text_centered(WIDTH // 2, y + 6, FOOTER, 1, MUTED)
    if y + 6 + 7 > HEIGHT:
        raise ValueError("layout overflows the canvas")
    return cv


def encode_png(canvas):
    raw = bytearray()
    stride = canvas.width * 3
    for row_i in range(canvas.height):
        raw.append(0)  # filter: none
        raw += canvas.pixels[row_i * stride:(row_i + 1) * stride]
    compressed = zlib.compress(bytes(raw), 9)

    def chunk(tag, data):
        out = struct.pack(">I", len(data)) + tag + data
        return out + struct.pack(">I", zlib.crc32(tag + data) & 0xFFFFFFFF)

    ihdr = struct.pack(">IIBBBBB", canvas.width, canvas.height, 8, 2, 0, 0, 0)
    return (
        b"\x89PNG\r\n\x1a\n"
        + chunk(b"IHDR", ihdr)
        + chunk(b"IDAT", compressed)
        + chunk(b"IEND", b"")
    )


def output_dir():
    env = os.environ.get("MAKEFUN_OUTPUT_DIR")
    if env:
        return Path(env)
    if Path("/output").is_dir():
        return Path("/output")
    return Path(__file__).resolve().parent


def main():
    canvas = build_image()
    png = encode_png(canvas)
    target = output_dir()
    target.mkdir(parents=True, exist_ok=True)
    path = target / "entry.png"
    path.write_bytes(png)
    print("wrote %s (%d bytes)" % (path, len(png)))
    return 0


if __name__ == "__main__":
    sys.exit(main())
