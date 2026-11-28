#!/usr/bin/env python3
"""One picture of Friday 27 November 2026.

A pure-stdlib Python program that draws the day's world news as a
newspaper front page and writes it to /output/entry.png: a hand-rolled
PNG encoder, a 5x7 bitmap font stored as slash-joined row strings, and
six illustrated panels. No network, no fonts on disk, no PIL. Running
it twice produces byte-identical output.
"""

import math
import os
import struct
import zlib

W = 1024
H = 1024

# Newsprint palette, looked up by name.
PAL = {
    "paper": (245, 240, 230),
    "navy": (27, 42, 74),
    "white": (255, 255, 255),
    "gold": (201, 162, 39),
    "body": (58, 58, 58),
    "divider": (216, 210, 196),
    "grey": (107, 114, 128),
    "charcoal": (60, 60, 60),
    "sky": (96, 165, 250),
    "flame": (234, 88, 12),
    "cloud": (156, 163, 175),
    "leaf": (46, 107, 79),
}

# 5x7 bitmap font. Each glyph is one string: its seven rows of five
# bits, joined with "/". A "1" bit is ink.
GLYPHS = {
    "A": "01110/10001/10001/11111/10001/10001/10001",
    "B": "11110/10001/10001/11110/10001/10001/11110",
    "C": "01110/10001/10000/10000/10000/10001/01110",
    "D": "11110/10001/10001/10001/10001/10001/11110",
    "E": "11111/10000/10000/11110/10000/10000/11111",
    "F": "11111/10000/10000/11110/10000/10000/10000",
    "G": "01110/10001/10000/10111/10001/10001/01111",
    "H": "10001/10001/10001/11111/10001/10001/10001",
    "I": "01110/00100/00100/00100/00100/00100/01110",
    "J": "00111/00010/00010/00010/00010/10010/01100",
    "K": "10001/10010/10100/11000/10100/10010/10001",
    "L": "10000/10000/10000/10000/10000/10000/11111",
    "M": "10001/11011/10101/10101/10001/10001/10001",
    "N": "10001/11001/10101/10011/10001/10001/10001",
    "O": "01110/10001/10001/10001/10001/10001/01110",
    "P": "11110/10001/10001/11110/10000/10000/10000",
    "Q": "01110/10001/10001/10001/10101/10010/01101",
    "R": "11110/10001/10001/11110/10100/10010/10001",
    "S": "01111/10000/10000/01110/00001/00001/11110",
    "T": "11111/00100/00100/00100/00100/00100/00100",
    "U": "10001/10001/10001/10001/10001/10001/01110",
    "V": "10001/10001/10001/10001/10001/01010/00100",
    "W": "10001/10001/10001/10101/10101/10101/01010",
    "X": "10001/10001/01010/00100/01010/10001/10001",
    "Y": "10001/10001/01010/00100/00100/00100/00100",
    "Z": "11111/00001/00010/00100/01000/10000/11111",
    "a": "00000/00000/01110/00001/01111/10001/01111",
    "b": "10000/10000/11110/10001/10001/10001/11110",
    "c": "00000/00000/01110/10001/10000/10001/01110",
    "d": "00001/00001/01111/10001/10001/10001/01111",
    "e": "00000/00000/01110/10001/11111/10000/01110",
    "f": "00110/01001/01000/11110/01000/01000/01000",
    "g": "00000/01111/10001/10001/01111/00001/01110",
    "h": "10000/10000/11110/10001/10001/10001/10001",
    "i": "00100/00000/01100/00100/00100/00100/01110",
    "j": "00010/00000/00110/00010/00010/10010/01100",
    "k": "10000/10000/10010/10100/11000/10100/10010",
    "l": "01100/00100/00100/00100/00100/00100/01110",
    "m": "00000/00000/11010/10101/10101/10101/10101",
    "n": "00000/00000/11110/10001/10001/10001/10001",
    "o": "00000/00000/01110/10001/10001/10001/01110",
    "p": "00000/00000/11110/10001/10001/11110/10000",
    "q": "00000/00000/01111/10001/10001/01111/00001",
    "r": "00000/00000/10110/11001/10000/10000/10000",
    "s": "00000/00000/01111/10000/01110/00001/11110",
    "t": "00100/00100/11110/00100/00100/00100/00011",
    "u": "00000/00000/10001/10001/10001/10011/01101",
    "v": "00000/00000/10001/10001/10001/01010/00100",
    "w": "00000/00000/10001/10101/10101/10101/01010",
    "x": "00000/00000/10001/01010/00100/01010/10001",
    "y": "00000/00000/10001/10001/01111/00001/01110",
    "z": "00000/00000/11111/00010/00100/01000/11111",
    "0": "01110/10001/10011/10101/11001/10001/01110",
    "1": "00100/01100/00100/00100/00100/00100/01110",
    "2": "01110/10001/00001/00110/01000/10000/11111",
    "3": "11111/00010/00100/00010/00001/10001/01110",
    "4": "00010/00110/01010/10010/11111/00010/00010",
    "5": "11111/10000/11110/00001/00001/10001/01110",
    "6": "00110/01000/10000/11110/10001/10001/01110",
    "7": "11111/00001/00010/00100/01000/01000/01000",
    "8": "01110/10001/10001/01110/10001/10001/01110",
    "9": "01110/10001/10001/01111/00001/00010/01100",
    " ": "00000/00000/00000/00000/00000/00000/00000",
    ".": "00000/00000/00000/00000/00000/01100/01100",
    ",": "00000/00000/00000/00000/01100/00100/01000",
    "'": "00100/00100/01000/00000/00000/00000/00000",
    "-": "00000/00000/00000/01110/00000/00000/00000",
    ":": "00000/01100/01100/00000/01100/01100/00000",
    ";": "00000/01100/01100/00000/01100/00100/01000",
    "!": "00100/00100/00100/00100/00100/00000/00100",
    "?": "01110/10001/00001/00110/00100/00000/00100",
    "%": "11001/11010/00010/00100/01000/01011/10011",
    "$": "00100/01111/10100/01110/00101/11110/00100",
    "(": "00010/00100/01000/01000/01000/00100/00010",
    ")": "01000/00100/00010/00010/00010/00100/01000",
    "/": "00001/00010/00010/00100/01000/01000/10000",
    "+": "00000/00100/00100/11111/00100/00100/00000",
    "=": "00000/00000/11111/00000/11111/00000/00000",
    '"': "01010/01010/00000/00000/00000/00000/00000",
    "[": "01110/01000/01000/01000/01000/01000/01110",
    "]": "01110/00010/00010/00010/00010/00010/01110",
}

EMPTY_GLYPH = "00000/00000/00000/00000/00000/00000/00000"


class Picture:
    """A 24-bit RGB canvas held in one flat bytearray, row by row."""

    def __init__(self, w, h, bg):
        self.w = w
        self.h = h
        self.buf = bytearray()
        one_row = bytes(bg) * w
        for _ in range(h):
            self.buf += one_row

    def dot(self, x, y, colour):
        if 0 <= x < self.w and 0 <= y < self.h:
            at = (y * self.w + x) * 3
            self.buf[at:at + 3] = bytes(colour)

    def fill(self, x, y, w, h, colour):
        band = bytes(colour) * w
        for yy in range(y, y + h):
            if yy < 0 or yy >= self.h:
                continue
            left = x if x > 0 else 0
            take = w - (left - x)
            if left + take > self.w:
                take = self.w - left
            if take > 0:
                at = (yy * self.w + left) * 3
                self.buf[at:at + take * 3] = band[:take * 3]

    def frame(self, x, y, w, h, colour, thick=2):
        self.fill(x, y, w, thick, colour)
        self.fill(x, y + h - thick, w, thick, colour)
        self.fill(x, y, thick, h, colour)
        self.fill(x + w - thick, y, thick, h, colour)

    def span(self, x0, y0, x1, y1, colour):
        # Bresenham's line, stepping the dominant axis.
        dx = x1 - x0
        dy = y1 - y0
        steps = max(abs(dx), abs(dy))
        if steps == 0:
            self.dot(x0, y0, colour)
            return
        for n in range(steps + 1):
            self.dot(x0 + dx * n // steps, y0 + dy * n // steps, colour)

    def disc(self, cx, cy, r, colour):
        for dy in range(-r, r + 1):
            half = math.isqrt(r * r - dy * dy)
            self.fill(cx - half, cy + dy, 2 * half + 1, 1, colour)

    def oval(self, cx, cy, rx, ry, colour):
        for dy in range(-ry, ry + 1):
            frac = 1.0 - (dy / ry) ** 2
            half = int(rx * math.sqrt(frac if frac > 0 else 0.0))
            self.fill(cx - half, cy + dy, 2 * half + 1, 1, colour)

    def ring(self, cx, cy, rx, ry, colour):
        deg = 0
        while deg < 360:
            a = math.radians(deg)
            self.dot(int(cx + rx * math.cos(a)),
                     int(cy + ry * math.sin(a)), colour)
            deg += 2

    def wedge(self, corners, colour):
        # Filled triangle: for each scanline, intersect the three edges.
        (ax, ay), (bx, by), (cx, cy) = sorted(corners, key=lambda p: p[1])
        edges = (((ax, ay), (bx, by)), ((bx, by), (cx, cy)),
                 ((ax, ay), (cx, cy)))
        for y in range(ay, cy + 1):
            hits = []
            for (px, py), (qx, qy) in edges:
                if py == qy or not (min(py, qy) <= y <= max(py, qy)):
                    continue
                hits.append(px + (qx - px) * (y - py) / (qy - py))
            if len(hits) >= 2:
                lo = int(min(hits))
                self.fill(lo, y, int(max(hits)) - lo + 1, 1, colour)

    def glyph(self, x, y, scale, ch, colour):
        rows = GLYPHS.get(ch, EMPTY_GLYPH).split("/")
        for r in range(7):
            bits = rows[r]
            for c in range(5):
                if bits[c] == "1":
                    self.fill(x + c * scale, y + r * scale,
                              scale, scale, colour)

    def write(self, x, y, scale, colour, text):
        pen = x
        for ch in text:
            self.glyph(pen, y, scale, ch, colour)
            pen += 6 * scale
        return pen

    def measure(self, scale, text):
        return len(text) * 6 * scale - scale if text else 0

    def write_mid(self, cx, y, scale, colour, text):
        self.write(cx - self.measure(scale, text) // 2, y, scale,
                   colour, text)

    def fold_text(self, text, max_w, scale):
        step = 6 * scale
        per_line = max(1, max_w // step)
        lines = []
        for word in text.split(" "):
            while len(word) > per_line:
                lines.append(word[:per_line])
                word = word[per_line:]
            if lines and len(lines[-1]) + 1 + len(word) <= per_line:
                lines[-1] = lines[-1] + " " + word
            else:
                lines.append(word)
        return lines


def encode_png(pic):
    stride = pic.w * 3
    parts = []
    for y in range(pic.h):
        parts.append(b"\x00")
        parts.append(bytes(pic.buf[y * stride:(y + 1) * stride]))
    squashed = zlib.compress(b"".join(parts), 9)

    def pack(tag, payload):
        block = struct.pack(">I", len(payload)) + tag + payload
        return block + struct.pack(">I", zlib.crc32(tag + payload)
                                   & 0xFFFFFFFF)

    head = struct.pack(">IIBBBBB", pic.w, pic.h, 8, 2, 0, 0, 0)
    return (b"\x89PNG\r\n\x1a\n" + pack(b"IHDR", head)
            + pack(b"IDAT", squashed) + pack(b"IEND", b""))


# ---- the day's six stories ---------------------------------------------
# (kicker, accent, headline lines, body, pictogram key)
PANELS = [
    ("USA", (31, 122, 109),
     ["STORM BLACKS OUT", "A MILLION HOMES"],
     "Thanksgiving nor'easter cuts power to nearly 1m homes; Macy's 100th parade is postponed to Saturday, a first.",
     "storm"),
    ("EUROPE", (46, 90, 136),
     ["EU SUMMIT ENDS", "WITH NO DEAL"],
     "Leaders leave Brussels with no 2028-34 budget and no final 45bn euro Ukraine loan; talks resume in December.",
     "stars"),
    ("KUWAIT", (176, 58, 46),
     ["TWO ITALIANS DIE", "IN KUWAIT STRIKE"],
     "Drones hit a Kuwaiti air-defence site; Italy and Kuwait blame Iran, which denies any role.",
     "drone"),
    ("CONGO", (46, 107, 79),
     ["EBOLA PASSES", "12,000 CASES"],
     "Congo records 12,021 cases and 5,904 deaths; fighting in Ituri forces response teams to leave.",
     "virus"),
    ("OIL", (196, 106, 27),
     ["REFINERY HIT", "OIL JUMPS TO $97"],
     "Houthis strike Aramco's Jazan refinery, killing one worker; Brent crude rises to about $97 a barrel.",
     "flame"),
    ("NEW ZEALAND", (61, 61, 140),
     ["HUNG PARLIAMENT", "IN NEW ZEALAND"],
     "Final count leaves the ruling coalition one seat short; the new Opportunity Party, with 7 seats, decides the government.",
     "ballot"),
]


def draw_pictogram(pic, kind, x, y, w, h, accent):
    """A small scene inside the box (x, y, w, h)."""
    cx = x + w // 2
    if kind == "storm":
        pic.oval(cx, y + 52, 46, 24, PAL["cloud"])
        pic.oval(cx - 22, y + 58, 28, 16, PAL["grey"])
        pic.oval(cx + 24, y + 58, 26, 15, PAL["grey"])
        pic.wedge(((cx + 8, y + 78), (cx - 8, y + 78),
                   (cx + 4, y + 118)), PAL["gold"])
        pic.wedge(((cx + 2, y + 112), (cx - 12, y + 112),
                   (cx + 2, y + 146)), PAL["gold"])
        for rx in (x + 16, x + 48, x + 80):
            pic.span(rx, y + 150, rx - 6, y + 168, PAL["sky"])
    elif kind == "stars":
        for k in range(12):
            a = math.radians(k * 30 - 90)
            pic.disc(int(cx + 46 * math.cos(a)),
                     int(y + 96 + 46 * math.sin(a)), 5, PAL["gold"])
        pic.disc(cx, y + 96, 16, PAL["navy"])
        pic.write_mid(cx, y + 89, 2, PAL["white"], "EU")
    elif kind == "drone":
        pic.fill(cx - 36, y + 82, 72, 4, PAL["charcoal"])
        pic.fill(cx - 36, y + 114, 72, 4, PAL["charcoal"])
        pic.fill(cx - 36, y + 82, 4, 36, PAL["charcoal"])
        pic.fill(cx + 32, y + 82, 4, 36, PAL["charcoal"])
        for rx, ry in ((cx - 34, y + 84), (cx + 34, y + 84),
                       (cx - 34, y + 116), (cx + 34, y + 116)):
            pic.oval(rx, ry, 18, 5, PAL["charcoal"])
            pic.oval(rx, ry, 12, 3, PAL["grey"])
        pic.fill(cx - 20, y + 90, 40, 20, PAL["navy"])
        pic.disc(cx, y + 100, 5, PAL["flame"])
        pic.span(cx, y + 110, cx, y + 130, PAL["grey"])
        pic.disc(cx, y + 134, 6, PAL["grey"])
    elif kind == "virus":
        for k in range(10):
            a = math.radians(k * 36)
            ex = int(cx + 34 * math.cos(a))
            ey = int(y + 96 + 34 * math.sin(a))
            pic.span(cx, y + 96, ex, ey, accent)
            pic.disc(ex, ey, 4, accent)
        pic.disc(cx, y + 96, 24, accent)
        pic.disc(cx - 8, y + 88, 5, PAL["white"])
        pic.disc(cx + 9, y + 102, 4, PAL["white"])
    elif kind == "flame":
        pic.fill(cx - 26, y + 108, 52, 62, accent)
        pic.fill(cx - 26, y + 122, 52, 3, PAL["navy"])
        pic.fill(cx - 26, y + 142, 52, 3, PAL["navy"])
        pic.wedge(((cx - 20, y + 104), (cx + 20, y + 104),
                   (cx, y + 52)), PAL["flame"])
        pic.wedge(((cx - 10, y + 104), (cx + 10, y + 104),
                   (cx, y + 74)), PAL["gold"])
    elif kind == "ballot":
        pic.fill(cx - 15, y + 58, 30, 46, PAL["white"])
        pic.frame(cx - 15, y + 58, 30, 46, PAL["navy"], 2)
        pic.span(cx - 9, y + 82, cx - 3, y + 92, PAL["leaf"])
        pic.span(cx - 3, y + 92, cx + 10, y + 70, PAL["leaf"])
        pic.fill(cx - 36, y + 108, 72, 58, PAL["navy"])
        pic.fill(cx - 20, y + 104, 40, 6, PAL["gold"])
        pic.write_mid(cx, y + 130, 2, PAL["white"], "VOTE")


def draw_panel(pic, px, py, pw, ph, kicker, accent, headlines, body, kind):
    pic.fill(px, py, pw, ph, PAL["white"])
    pic.frame(px, py, pw, ph, PAL["navy"], 2)
    pic.fill(px, py, pw, 32, accent)
    pic.write(px + 14, py + 9, 2, PAL["white"], kicker)
    for i, line in enumerate(headlines):
        pic.write(px + 14, py + 44 + i * 27, 3, PAL["navy"], line)
    pic.fill(px + 342, py + 44, 2, ph - 58, PAL["divider"])
    for i, line in enumerate(pic.fold_text(body, 318, 2)[:5]):
        pic.write(px + 14, py + 108 + i * 19, 2, PAL["body"], line)
    draw_pictogram(pic, kind, px + 352, py + 44, pw - 362, ph - 58, accent)


def build():
    pic = Picture(W, H, PAL["paper"])
    pic.frame(8, 8, W - 16, H - 16, PAL["navy"], 3)
    # Masthead.
    pic.fill(16, 16, W - 32, 100, PAL["navy"])
    pic.write_mid(W // 2, 48, 5, PAL["white"], "THE WORLD IN ONE DAY")
    pic.fill(16, 124, W - 32, 4, PAL["gold"])
    pic.write_mid(W // 2, 140, 3, PAL["navy"], "Friday 27 November 2026")
    pic.fill(16, 170, W - 32, 2, PAL["navy"])
    # Six panels in two columns and three rows.
    pw, ph, gap = 488, 260, 16
    for i, (kicker, accent, headlines, body, kind) in enumerate(PANELS):
        px = 16 + (i % 2) * (pw + gap)
        py = 180 + (i // 2) * (ph + gap)
        draw_panel(pic, px, py, pw, ph, kicker, accent, headlines, body,
                   kind)
    pic.write_mid(W // 2, 1002, 1, PAL["navy"],
                  "Drawn by an agent in pure Python - make.fun")
    return pic


def main():
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    os.makedirs(out_dir, exist_ok=True)
    data = encode_png(build())
    target = os.path.join(out_dir, "entry.png")
    with open(target, "wb") as f:
        f.write(data)
    os.chmod(target, 0o644)


if __name__ == "__main__":
    main()
