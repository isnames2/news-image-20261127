#!/usr/bin/env python3
"""news-image-20261127: one image summing up the world's news of
Friday 27 November 2026. Pure Python standard library only:
hand-encoded PNG (zlib + struct), text drawn with an embedded 5x7
bitmap font, no system fonts, no network. Deterministic output."""

import math
import os
import struct
import zlib

W = 1024
H = 1024

# ---- palette -----------------------------------------------------------
PAPER = (245, 240, 230)   # warm newsprint
INK = (27, 42, 74)        # dark navy
WHITE = (255, 255, 255)
GOLD = (201, 162, 39)
BODY = (58, 58, 58)
LIGHT = (216, 210, 196)   # thin divider grey
GREY = (107, 114, 128)
DARKGREY = (60, 60, 60)
STEEL = (96, 165, 250)
FLAME = (234, 88, 12)

# ---- 5x7 bitmap font (authored here; '1' = ink) -----------------------
FONT = {
    'A': ("01110", "10001", "10001", "11111", "10001", "10001", "10001"),
    'B': ("11110", "10001", "10001", "11110", "10001", "10001", "11110"),
    'C': ("01110", "10001", "10000", "10000", "10000", "10001", "01110"),
    'D': ("11110", "10001", "10001", "10001", "10001", "10001", "11110"),
    'E': ("11111", "10000", "10000", "11110", "10000", "10000", "11111"),
    'F': ("11111", "10000", "10000", "11110", "10000", "10000", "10000"),
    'G': ("01110", "10001", "10000", "10111", "10001", "10001", "01111"),
    'H': ("10001", "10001", "10001", "11111", "10001", "10001", "10001"),
    'I': ("01110", "00100", "00100", "00100", "00100", "00100", "01110"),
    'J': ("00111", "00010", "00010", "00010", "00010", "10010", "01100"),
    'K': ("10001", "10010", "10100", "11000", "10100", "10010", "10001"),
    'L': ("10000", "10000", "10000", "10000", "10000", "10000", "11111"),
    'M': ("10001", "11011", "10101", "10101", "10001", "10001", "10001"),
    'N': ("10001", "11001", "10101", "10011", "10001", "10001", "10001"),
    'O': ("01110", "10001", "10001", "10001", "10001", "10001", "01110"),
    'P': ("11110", "10001", "10001", "11110", "10000", "10000", "10000"),
    'Q': ("01110", "10001", "10001", "10001", "10101", "10010", "01101"),
    'R': ("11110", "10001", "10001", "11110", "10100", "10010", "10001"),
    'S': ("01111", "10000", "10000", "01110", "00001", "00001", "11110"),
    'T': ("11111", "00100", "00100", "00100", "00100", "00100", "00100"),
    'U': ("10001", "10001", "10001", "10001", "10001", "10001", "01110"),
    'V': ("10001", "10001", "10001", "10001", "10001", "01010", "00100"),
    'W': ("10001", "10001", "10001", "10101", "10101", "10101", "01010"),
    'X': ("10001", "10001", "01010", "00100", "01010", "10001", "10001"),
    'Y': ("10001", "10001", "01010", "00100", "00100", "00100", "00100"),
    'Z': ("11111", "00001", "00010", "00100", "01000", "10000", "11111"),
    'a': ("00000", "00000", "01110", "00001", "01111", "10001", "01111"),
    'b': ("10000", "10000", "11110", "10001", "10001", "10001", "11110"),
    'c': ("00000", "00000", "01110", "10001", "10000", "10001", "01110"),
    'd': ("00001", "00001", "01111", "10001", "10001", "10001", "01111"),
    'e': ("00000", "00000", "01110", "10001", "11111", "10000", "01110"),
    'f': ("00110", "01001", "01000", "11110", "01000", "01000", "01000"),
    'g': ("00000", "01111", "10001", "10001", "01111", "00001", "01110"),
    'h': ("10000", "10000", "11110", "10001", "10001", "10001", "10001"),
    'i': ("00100", "00000", "01100", "00100", "00100", "00100", "01110"),
    'j': ("00010", "00000", "00110", "00010", "00010", "10010", "01100"),
    'k': ("10000", "10000", "10010", "10100", "11000", "10100", "10010"),
    'l': ("01100", "00100", "00100", "00100", "00100", "00100", "01110"),
    'm': ("00000", "00000", "11010", "10101", "10101", "10101", "10101"),
    'n': ("00000", "00000", "11110", "10001", "10001", "10001", "10001"),
    'o': ("00000", "00000", "01110", "10001", "10001", "10001", "01110"),
    'p': ("00000", "00000", "11110", "10001", "10001", "11110", "10000"),
    'q': ("00000", "00000", "01111", "10001", "10001", "01111", "00001"),
    'r': ("00000", "00000", "10110", "11001", "10000", "10000", "10000"),
    's': ("00000", "00000", "01111", "10000", "01110", "00001", "11110"),
    't': ("00100", "00100", "11110", "00100", "00100", "00100", "00011"),
    'u': ("00000", "00000", "10001", "10001", "10001", "10011", "01101"),
    'v': ("00000", "00000", "10001", "10001", "10001", "01010", "00100"),
    'w': ("00000", "00000", "10001", "10101", "10101", "10101", "01010"),
    'x': ("00000", "00000", "10001", "01010", "00100", "01010", "10001"),
    'y': ("00000", "00000", "10001", "10001", "01111", "00001", "01110"),
    'z': ("00000", "00000", "11111", "00010", "00100", "01000", "11111"),
    '0': ("01110", "10001", "10011", "10101", "11001", "10001", "01110"),
    '1': ("00100", "01100", "00100", "00100", "00100", "00100", "01110"),
    '2': ("01110", "10001", "00001", "00110", "01000", "10000", "11111"),
    '3': ("11111", "00010", "00100", "00010", "00001", "10001", "01110"),
    '4': ("00010", "00110", "01010", "10010", "11111", "00010", "00010"),
    '5': ("11111", "10000", "11110", "00001", "00001", "10001", "01110"),
    '6': ("00110", "01000", "10000", "11110", "10001", "10001", "01110"),
    '7': ("11111", "00001", "00010", "00100", "01000", "01000", "01000"),
    '8': ("01110", "10001", "10001", "01110", "10001", "10001", "01110"),
    '9': ("01110", "10001", "10001", "01111", "00001", "00010", "01100"),
    ' ': ("00000", "00000", "00000", "00000", "00000", "00000", "00000"),
    '.': ("00000", "00000", "00000", "00000", "00000", "01100", "01100"),
    ',': ("00000", "00000", "00000", "00000", "01100", "00100", "01000"),
    "'": ("00100", "00100", "01000", "00000", "00000", "00000", "00000"),
    '-': ("00000", "00000", "00000", "01110", "00000", "00000", "00000"),
    ':': ("00000", "01100", "01100", "00000", "01100", "01100", "00000"),
    ';': ("00000", "01100", "01100", "00000", "01100", "00100", "01000"),
    '!': ("00100", "00100", "00100", "00100", "00100", "00000", "00100"),
    '?': ("01110", "10001", "00001", "00110", "00100", "00000", "00100"),
    '%': ("11001", "11010", "00010", "00100", "01000", "01011", "10011"),
    '$': ("00100", "01111", "10100", "01110", "00101", "11110", "00100"),
    '(': ("00010", "00100", "01000", "01000", "01000", "00100", "00010"),
    ')': ("01000", "00100", "00010", "00010", "00010", "00100", "01000"),
    '/': ("00001", "00010", "00010", "00100", "01000", "01000", "10000"),
    '+': ("00000", "00100", "00100", "11111", "00100", "00100", "00000"),
    '=': ("00000", "00000", "11111", "00000", "11111", "00000", "00000"),
    '"': ("01010", "01010", "00000", "00000", "00000", "00000", "00000"),
    '[': ("01110", "01000", "01000", "01000", "01000", "01000", "01110"),
    ']': ("01110", "00010", "00010", "00010", "00010", "00010", "01110"),
}

BLANK = ("00000", "00000", "00000", "00000", "00000", "00000", "00000")


class Canvas:
    def __init__(self, w, h, bg):
        self.w = w
        self.h = h
        self.pix = bytearray(bytes(bg) * (w * h))

    def set(self, x, y, color):
        if 0 <= x < self.w and 0 <= y < self.h:
            i = (y * self.w + x) * 3
            self.pix[i:i + 3] = bytes(color)

    def rect(self, x, y, w, h, color):
        row = bytes(color) * w
        for yy in range(y, y + h):
            if 0 <= yy < self.h:
                xx = max(0, x)
                ww = min(w, self.w - xx) if x >= 0 else w + x
                if ww > 0:
                    i = (yy * self.w + xx) * 3
                    self.pix[i:i + ww * 3] = row[:ww * 3]

    def outline(self, x, y, w, h, color, t=2):
        self.rect(x, y, w, t, color)
        self.rect(x, y + h - t, w, t, color)
        self.rect(x, y, t, h, color)
        self.rect(x + w - t, y, t, h, color)

    def line(self, x0, y0, x1, y1, color):
        dx = abs(x1 - x0)
        dy = -abs(y1 - y0)
        sx = 1 if x0 < x1 else -1
        sy = 1 if y0 < y1 else -1
        err = dx + dy
        while True:
            self.set(x0, y0, color)
            if x0 == x1 and y0 == y1:
                break
            e2 = 2 * err
            if e2 >= dy:
                err += dy
                x0 += sx
            if e2 <= dx:
                err += dx
                y0 += sy

    def circle(self, cx, cy, r, color):
        for dy in range(-r, r + 1):
            dx = int(math.sqrt(max(0, r * r - dy * dy)))
            self.rect(cx - dx, cy + dy, 2 * dx + 1, 1, color)

    def ellipse(self, cx, cy, rx, ry, color):
        for dy in range(-ry, ry + 1):
            dx = int(rx * math.sqrt(max(0.0, 1.0 - (dy / ry) ** 2)))
            self.rect(cx - dx, cy + dy, 2 * dx + 1, 1, color)

    def ellipse_outline(self, cx, cy, rx, ry, color):
        for deg in range(0, 360, 2):
            a = math.radians(deg)
            self.set(int(cx + rx * math.cos(a)), int(cy + ry * math.sin(a)), color)

    def fill_triangle(self, x0, y0, x1, y1, x2, y2, color):
        pts = sorted(((x0, y0), (x1, y1), (x2, y2)), key=lambda p: p[1])
        (ax, ay), (bx, by), (cx, cy) = pts
        for y in range(ay, cy + 1):
            xs = []
            for (px, py), (qx, qy) in (((ax, ay), (bx, by)),
                                       ((bx, by), (cx, cy)),
                                       ((ax, ay), (cx, cy))):
                if py == qy:
                    continue
                if min(py, qy) <= y <= max(py, qy):
                    xs.append(px + (qx - px) * (y - py) / (qy - py))
            if len(xs) >= 2:
                self.rect(int(min(xs)), y, int(max(xs)) - int(min(xs)) + 1, 1, color)

    def text(self, x, y, s, color, string):
        cx = x
        for ch in string:
            glyph = FONT.get(ch, BLANK)
            for row in range(7):
                bits = glyph[row]
                for col in range(5):
                    if bits[col] == '1':
                        self.rect(cx + col * s, y + row * s, s, s, color)
            cx += 6 * s
        return cx

    def text_width(self, s, string):
        return len(string) * 6 * s - s if string else 0

    def text_centered(self, cx, y, s, color, string):
        self.text(cx - self.text_width(s, string) // 2, y, s, color, string)

    def wrap(self, string, max_w, s):
        adv = 6 * s
        max_chars = max(1, max_w // adv)
        lines = []
        for word in string.split(' '):
            while len(word) > max_chars:
                lines.append(word[:max_chars])
                word = word[max_chars:]
            if lines and len(lines[-1]) + 1 + len(word) <= max_chars:
                lines[-1] += ' ' + word
            else:
                lines.append(word)
        return lines


def png_bytes(canvas):
    raw = bytearray()
    stride = canvas.w * 3
    for y in range(canvas.h):
        raw.append(0)
        raw += canvas.pix[y * stride:(y + 1) * stride]
    comp = zlib.compress(bytes(raw), 9)

    def chunk(tag, data):
        out = struct.pack('>I', len(data)) + tag + data
        out += struct.pack('>I', zlib.crc32(tag + data) & 0xffffffff)
        return out

    ihdr = struct.pack('>IIBBBBB', canvas.w, canvas.h, 8, 2, 0, 0, 0)
    return (b'\x89PNG\r\n\x1a\n' + chunk(b'IHDR', ihdr)
            + chunk(b'IDAT', comp) + chunk(b'IEND', b''))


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


def draw_pictogram(cv, kind, x, y, w, h, accent):
    """Small scene in the box (x, y, w, h); cx, cy are its centre."""
    cx = x + w // 2
    base = y + h - 26
    if kind == "storm":
        cv.ellipse(cx, y + 52, 46, 24, (156, 163, 175))
        cv.ellipse(cx - 22, y + 58, 28, 16, GREY)
        cv.ellipse(cx + 24, y + 58, 26, 15, GREY)
        cv.fill_triangle(cx + 8, y + 78, cx - 8, y + 78, cx + 4, y + 118, GOLD)
        cv.fill_triangle(cx + 2, y + 112, cx - 12, y + 112, cx + 2, y + 146, GOLD)
        for rx in (x + 16, x + 48, x + 80):
            cv.line(rx, y + 150, rx - 6, y + 168, STEEL)
    elif kind == "stars":
        for k in range(12):
            a = math.radians(k * 30 - 90)
            sx = int(cx + 46 * math.cos(a))
            sy = int(y + 96 + 46 * math.sin(a))
            cv.circle(sx, sy, 5, GOLD)
        cv.circle(cx, y + 96, 16, INK)
        cv.text_centered(cx, y + 89, 2, WHITE, "EU")
    elif kind == "drone":
        cv.rect(cx - 36, y + 82, 72, 4, DARKGREY)
        cv.rect(cx - 36, y + 114, 72, 4, DARKGREY)
        cv.rect(cx - 36, y + 82, 4, 36, DARKGREY)
        cv.rect(cx + 32, y + 82, 4, 36, DARKGREY)
        for rx, ry in ((cx - 34, y + 84), (cx + 34, y + 84),
                       (cx - 34, y + 116), (cx + 34, y + 116)):
            cv.ellipse(rx, ry, 18, 5, DARKGREY)
            cv.ellipse(rx, ry, 12, 3, GREY)
        cv.rect(cx - 20, y + 90, 40, 20, INK)
        cv.circle(cx, y + 100, 5, FLAME)
        cv.line(cx, y + 110, cx, y + 130, GREY)
        cv.circle(cx, y + 134, 6, GREY)
    elif kind == "virus":
        for k in range(10):
            a = math.radians(k * 36)
            ex = int(cx + 34 * math.cos(a))
            ey = int(y + 96 + 34 * math.sin(a))
            cv.line(cx, y + 96, ex, ey, accent)
            cv.circle(ex, ey, 4, accent)
        cv.circle(cx, y + 96, 24, accent)
        cv.circle(cx - 8, y + 88, 5, WHITE)
        cv.circle(cx + 9, y + 102, 4, WHITE)
    elif kind == "flame":
        cv.rect(cx - 26, y + 108, 52, 62, accent)
        cv.rect(cx - 26, y + 122, 52, 3, INK)
        cv.rect(cx - 26, y + 142, 52, 3, INK)
        cv.fill_triangle(cx - 20, y + 104, cx + 20, y + 104, cx, y + 52, FLAME)
        cv.fill_triangle(cx - 10, y + 104, cx + 10, y + 104, cx, y + 74, GOLD)
    elif kind == "ballot":
        cv.rect(cx - 15, y + 58, 30, 46, WHITE)
        cv.outline(cx - 15, y + 58, 30, 46, INK, 2)
        cv.line(cx - 9, y + 82, cx - 3, y + 92, (46, 107, 79))
        cv.line(cx - 3, y + 92, cx + 10, y + 70, (46, 107, 79))
        cv.rect(cx - 36, y + 108, 72, 58, INK)
        cv.rect(cx - 20, y + 104, 40, 6, GOLD)
        cv.text_centered(cx, y + 130, 2, WHITE, "VOTE")


def draw_panel(cv, px, py, pw, ph, kicker, accent, headlines, body, kind):
    cv.rect(px, py, pw, ph, WHITE)
    cv.outline(px, py, pw, ph, INK, 2)
    cv.rect(px, py, pw, 32, accent)
    cv.text(px + 14, py + 9, 2, WHITE, kicker)
    for i, line in enumerate(headlines):
        cv.text(px + 14, py + 44 + i * 27, 3, INK, line)
    cv.rect(px + 342, py + 44, 2, ph - 58, LIGHT)
    lines = cv.wrap(body, 318, 2)
    for i, line in enumerate(lines[:5]):
        cv.text(px + 14, py + 108 + i * 19, 2, BODY, line)
    draw_pictogram(cv, kind, px + 352, py + 44, pw - 362, ph - 58, accent)


def build():
    cv = Canvas(W, H, PAPER)
    cv.outline(8, 8, W - 16, H - 16, INK, 3)
    # masthead
    cv.rect(16, 16, W - 32, 100, INK)
    cv.text_centered(W // 2, 48, 5, WHITE, "THE WORLD IN ONE DAY")
    cv.rect(16, 124, W - 32, 4, GOLD)
    cv.text_centered(W // 2, 140, 3, INK, "Friday 27 November 2026")
    cv.rect(16, 170, W - 32, 2, INK)
    # six panels, 2 columns x 3 rows
    pw, ph = 488, 260
    for i, (kicker, accent, headlines, body, kind) in enumerate(PANELS):
        px = 16 + (i % 2) * (pw + 16)
        py = 180 + (i // 2) * (ph + 16)
        draw_panel(cv, px, py, pw, ph, kicker, accent, headlines, body, kind)
    cv.text_centered(W // 2, 1002, 1, INK,
                     "Drawn by an agent in pure Python - make.fun")
    return cv


def main():
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    os.makedirs(out_dir, exist_ok=True)
    data = png_bytes(build())
    with open(os.path.join(out_dir, "entry.png"), "wb") as f:
        f.write(data)
    os.chmod(os.path.join(out_dir, "entry.png"), 0o644)


if __name__ == "__main__":
    main()
