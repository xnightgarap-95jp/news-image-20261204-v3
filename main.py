#!/usr/bin/env python3
"""news-image-20261204 v3 — Friday 4 December 2026 in one image.

Draws a newspaper front page (1024x1024 PNG) summing up the day's world
news: 10 hero stories with drawn scenes, a numbers strip, a UTC timeline,
a world map with pins, and 10 more briefs. Python standard library only,
no network, fully deterministic: two runs write identical bytes.

Run:  mkdir -p out && MAKEFUN_OUTPUT_DIR=out python3 main.py
"""
import os
import struct
import zlib

W, H = 1024, 1024

# ---------------------------------------------------------------- palette
PAPER = (247, 243, 232)
CARD = (255, 255, 255)
INK = (22, 22, 22)
NAVY = (16, 32, 58)
NAVY2 = (30, 52, 84)
RED = (164, 31, 31)
GOLD = (201, 162, 39)
GOLD_L = (214, 182, 90)
TEAL = (13, 88, 88)
GREY = (112, 109, 100)
LINE = (200, 194, 178)
SKY = (158, 192, 214)
SKY_D = (52, 74, 96)
SEA = (34, 66, 96)
SEA_L = (74, 110, 138)
GREEN = (46, 110, 62)
GREEN_D = (28, 74, 42)
ORANGE = (226, 110, 32)
AMBER = (232, 164, 32)
MAP_LAND = (196, 206, 170)
MAP_SEA = (206, 222, 232)
WHITE = (255, 255, 255)
CREAM = (236, 230, 214)
DARK_TXT = (232, 234, 238)

# ------------------------------------------------------- stroke font (4x6)
# Each glyph: list of polylines; each polyline is a space-separated list of
# "x,y" grid points (x 0..4, y 0..6, y grows down). Text is upper-cased.
FONT = {
    'A': ["0,6 2,0 4,6", "1,4 3,4"],
    'B': ["0,0 0,6", "0,0 3,0 4,1 4,2 3,3 0,3", "0,3 3,3 4,4 4,5 3,6 0,6"],
    'C': ["4,1 3,0 1,0 0,1 0,5 1,6 3,6 4,5"],
    'D': ["0,0 0,6 3,6 4,5 4,1 3,0 0,0"],
    'E': ["4,0 0,0 0,6 4,6", "0,3 3,3"],
    'F': ["4,0 0,0 0,6", "0,3 3,3"],
    'G': ["4,1 3,0 1,0 0,1 0,5 1,6 3,6 4,5 4,3 2,3"],
    'H': ["0,0 0,6", "4,0 4,6", "0,3 4,3"],
    'I': ["2,0 2,6", "0,0 4,0", "0,6 4,6"],
    'J': ["0,0 4,0", "4,0 4,5 3,6 1,6 0,5"],
    'K': ["0,0 0,6", "4,0 0,3 4,6"],
    'L': ["0,0 0,6 4,6"],
    'M': ["0,6 0,0 2,3 4,0 4,6"],
    'N': ["0,6 0,0 4,6 4,0"],
    'O': ["1,0 3,0 4,1 4,5 3,6 1,6 0,5 0,1 1,0"],
    'P': ["0,6 0,0 3,0 4,1 4,2 3,3 0,3"],
    'Q': ["1,0 3,0 4,1 4,5 3,6 1,6 0,5 0,1 1,0", "3,4 4,6"],
    'R': ["0,6 0,0 3,0 4,1 4,2 3,3 0,3", "2,3 4,6"],
    'S': ["4,1 3,0 1,0 0,1 0,2 1,3 3,3 4,4 4,5 3,6 1,6 0,5"],
    'T': ["0,0 4,0", "2,0 2,6"],
    'U': ["0,0 0,5 1,6 3,6 4,5 4,0"],
    'V': ["0,0 2,6 4,0"],
    'W': ["0,0 1,6 2,3 3,6 4,0"],
    'X': ["0,0 4,6", "4,0 0,6"],
    'Y': ["0,0 2,3 4,0", "2,3 2,6"],
    'Z': ["0,0 4,0 0,6 4,6"],
    '0': ["1,0 3,0 4,1 4,5 3,6 1,6 0,5 0,1 1,0", "1,5 3,1"],
    '1': ["1,1 2,0 2,6", "0,6 4,6"],
    '2': ["0,1 1,0 3,0 4,1 4,2 0,6 4,6"],
    '3': ["0,1 1,0 3,0 4,1 4,2 3,3 1,3", "3,3 4,4 4,5 3,6 1,6 0,5"],
    '4': ["0,0 0,3 4,3", "3,0 3,6"],
    '5': ["4,0 0,0 0,3 3,3 4,4 4,5 3,6 1,6 0,5"],
    '6': ["4,1 3,0 1,0 0,1 0,5 1,6 3,6 4,5 4,4 3,3 0,3"],
    '7': ["0,0 4,0 2,6"],
    '8': ["1,0 3,0 4,1 4,2 3,3 1,3 0,2 0,1 1,0", "1,3 3,3 4,4 4,5 3,6 1,6 0,5 0,4 1,3"],
    '9': ["0,3 1,3 2,3 3,3 4,2 4,1 3,0 1,0 0,1 0,3 0,5 1,6 3,6 4,5"],
    ' ': [],
    '.': ["2,6 2,6"],
    ',': ["2,5 2,6 1,6"],
    ':': ["2,2 2,2", "2,5 2,5"],
    ';': ["2,2 2,2", "2,4 2,6 1,6"],
    "'": ["2,0 1,2"],
    '-': ["0,3 4,3"],
    '(': ["3,0 2,1 2,5 3,6"],
    ')': ["1,0 2,1 2,5 1,6"],
    '/': ["4,0 0,6"],
    '%': ["0,1 1,0 1,1 0,2", "4,0 0,6", "3,5 4,4 4,5 3,6"],
    '+': ["2,1 2,5", "0,3 4,3"],
    '=': ["0,2 4,2", "0,4 4,4"],
    '!': ["2,0 2,4", "2,5 2,5"],
    '?': ["1,0 3,0 4,1 4,2 3,3 2,3 2,4", "2,5 2,5"],
    '&': ["3,0 1,0 0,1 0,2 1,3 3,3 4,4 4,5 3,6 1,6 0,5", "1,3 4,0"],
    '$': ["2,0 2,6", "4,1 3,0 1,0 0,1 0,2 1,3 3,3 4,4 4,5 3,6 1,6 0,5"],
    '*': ["2,0 2,6", "0,1 4,5", "4,1 0,5"],
    '"': ["1,0 1,1", "3,0 3,1"],
}

ADV = 5  # advance units per character


def text_width(s, scale):
    return len(s) * ADV * scale


def wrap_text(s, scale, max_w):
    """Greedy word wrap; returns list of lines, each <= max_w px."""
    words = s.split(' ')
    lines, cur = [], ''
    for w in words:
        trial = w if not cur else cur + ' ' + w
        if text_width(trial, scale) <= max_w or not cur:
            cur = trial
        else:
            lines.append(cur)
            cur = w
    if cur:
        lines.append(cur)
    return lines


# ------------------------------------------------------------------- canvas
class Canvas:
    def __init__(self, w, h, bg):
        self.w, self.h = w, h
        self.buf = bytearray(bytes(bg) * (w * h))
        self.cx0, self.cy0, self.cx1, self.cy1 = 0, 0, w, h

    def clip(self, x0, y0, x1, y1):
        self.cx0 = max(0, x0)
        self.cy0 = max(0, y0)
        self.cx1 = min(self.w, x1)
        self.cy1 = min(self.h, y1)

    def unclip(self):
        self.cx0, self.cy0, self.cx1, self.cy1 = 0, 0, self.w, self.h

    def _row(self, y, x0, x1, c):
        if y < self.cy0 or y >= self.cy1:
            return
        a = max(x0, self.cx0)
        b = min(x1, self.cx1)
        if b <= a:
            return
        i = (y * self.w + a) * 3
        self.buf[i:(y * self.w + b) * 3] = bytes(c) * (b - a)

    def rect(self, x, y, w, h, c):
        for yy in range(y, y + h):
            self._row(yy, x, x + w, c)

    def frame(self, x, y, w, h, c, t=1):
        self.rect(x, y, w, t, c)
        self.rect(x, y + h - t, w, t, c)
        self.rect(x, y, t, h, c)
        self.rect(x + w - t, y, t, h, c)

    def _px(self, x, y, c):
        if self.cx0 <= x < self.cx1 and self.cy0 <= y < self.cy1:
            i = (y * self.w + x) * 3
            self.buf[i:i + 3] = bytes(c)

    def line(self, x0, y0, x1, y1, c, th=1):
        dx, dy = abs(x1 - x0), abs(y1 - y0)
        sx = 1 if x0 < x1 else -1
        sy = 1 if y0 < y1 else -1
        err, x, y = dx - dy, x0, y0
        r = th // 2
        while True:
            self.rect(x - r, y - r, th, th, c)
            if x == x1 and y == y1:
                break
            e2 = 2 * err
            if e2 > -dy:
                err -= dy
                x += sx
            if e2 < dx:
                err += dx
                y += sy

    def circle(self, cx, cy, r, c):
        for dy in range(-r, r + 1):
            dx = int((r * r - dy * dy) ** 0.5)
            self._row(cy + dy, cx - dx, cx + dx + 1, c)

    def ring(self, cx, cy, r, c, th=2):
        for dy in range(-r, r + 1):
            dx = int((r * r - dy * dy) ** 0.5)
            inner = int(max(0, (r - th) ** 2 - dy * dy) ** 0.5) if abs(dy) < r - th else 0
            self._row(cy + dy, cx - dx, cx - inner + 1, c)
            self._row(cy + dy, cx + inner, cx + dx + 1, c)

    def poly(self, pts, c):
        """Filled polygon, scanline fill."""
        ys = [p[1] for p in pts]
        for y in range(max(min(ys), self.cy0), min(max(ys) + 1, self.cy1)):
            xs = []
            n = len(pts)
            for i in range(n):
                x0, y0 = pts[i]
                x1, y1 = pts[(i + 1) % n]
                if (y0 <= y < y1) or (y1 <= y < y0):
                    xs.append(x0 + (y - y0) * (x1 - x0) / (y1 - y0))
            xs.sort()
            for i in range(0, len(xs) - 1, 2):
                self._row(y, int(xs[i]), int(xs[i + 1]) + 1, c)

    def text(self, x, y, s, scale, c, align='l'):
        s = s.upper()
        w = text_width(s, scale)
        if align == 'r':
            x -= w
        elif align == 'c':
            x -= w // 2
        th = max(1, scale // 2)
        for ch in s:
            for stroke in FONT.get(ch, []):
                pts = []
                for tok in stroke.split(' '):
                    gx, gy = tok.split(',')
                    pts.append((x + int(gx) * scale, y + int(gy) * scale))
                if len(pts) == 1:
                    self.rect(pts[0][0] - th // 2, pts[0][1] - th // 2, th, th, c)
                else:
                    for a, b in zip(pts, pts[1:]):
                        self.line(a[0], a[1], b[0], b[1], c, th)
            x += ADV * scale
        return w

    def png_bytes(self):
        raw = bytearray()
        stride = self.w * 3
        for y in range(self.h):
            raw.append(0)
            raw += self.buf[y * stride:(y + 1) * stride]
        ihdr = struct.pack('>IIBBBBB', self.w, self.h, 8, 2, 0, 0, 0)
        idat = zlib.compress(bytes(raw), 9)

        def chunk(tag, data):
            out = struct.pack('>I', len(data)) + tag + data
            return out + struct.pack('>I', zlib.crc32(tag + data) & 0xffffffff)

        return (b'\x89PNG\r\n\x1a\n' + chunk(b'IHDR', ihdr)
                + chunk(b'IDAT', idat) + chunk(b'IEND', b''))


# ------------------------------------------------------------------- scenes
# Every scene draws only inside rect (x, y, w, h); the caller clips to it.

def scene_kyiv(cv, x, y, w, h):
    cv.rect(x, y, w, h, SKY_D)
    cv.rect(x, y + h - 26, w, 26, (38, 44, 58))
    # skyline silhouettes
    cv.rect(x + 8, y + h - 62, 34, 36, (24, 30, 44))
    cv.rect(x + 52, y + h - 76, 26, 50, (24, 30, 44))
    cv.rect(x + 88, y + h - 56, 40, 30, (24, 30, 44))
    cv.rect(x + 138, y + h - 70, 30, 44, (24, 30, 44))
    cv.rect(x + 178, y + h - 58, 36, 32, (24, 30, 44))
    cv.rect(x + 224, y + h - 80, 28, 54, (24, 30, 44))
    cv.rect(x + 262, y + h - 60, 34, 34, (24, 30, 44))
    # lit windows
    for wx in (16, 30, 60, 66, 96, 112, 146, 156, 186, 200, 232, 240, 270, 284):
        cv.rect(x + wx, y + h - 48, 4, 5, GOLD_L)
    # Ukrainian flag on a pole
    cv.line(x + 292, y + 8, x + 292, y + 40, INK, 2)
    cv.rect(x + 292, y + 8, 26, 8, (0, 91, 187))
    cv.rect(x + 292, y + 16, 26, 8, (255, 213, 0))
    # 13 candles along the bottom
    for i in range(13):
        cx = x + 12 + i * 22
        cv.rect(cx, y + h - 20, 5, 14, (240, 236, 220))
        cv.circle(cx + 2, y + h - 24, 3, ORANGE)


def scene_rbi(cv, x, y, w, h):
    cv.rect(x, y, w, h, (214, 228, 196))
    # bank: pediment + columns
    cv.poly([(x + 30, y + 12), (x + w - 30, y + 12), (x + w - 60, y + 34), (x + 60, y + 34)], NAVY2)
    cv.rect(x + 24, y + 34, w - 48, 6, NAVY)
    for cx in (44, 84, 124, 164, 204, 244):
        cv.rect(x + cx, y + 40, 12, h - 52, NAVY2)
    cv.rect(x + 20, y + h - 14, w - 40, 8, NAVY)
    # big rate in a white tablet
    cv.rect(x + w - 118, y + 8, 104, 30, WHITE)
    cv.frame(x + w - 118, y + 8, 104, 30, RED, 2)
    cv.text(x + w - 112, y + 13, "6.00%", 3, RED)
    # up arrow
    cv.line(x + 296, y + 62, x + 296, y + 34, GREEN, 4)
    cv.line(x + 296, y + 34, x + 286, y + 46, GREEN, 4)
    cv.line(x + 296, y + 34, x + 306, y + 46, GREEN, 4)


def scene_hormuz(cv, x, y, w, h):
    cv.rect(x, y, w, h, SEA)
    cv.circle(x + w - 46, y + 20, 14, (232, 220, 180))
    # sea bands
    cv.rect(x, y + h - 34, w, 6, SEA_L)
    cv.rect(x, y + h - 20, w, 6, SEA_L)
    # tanker
    cv.rect(x + 30, y + h - 62, 190, 22, (20, 24, 30))
    cv.rect(x + 46, y + h - 78, 34, 16, (20, 24, 30))
    cv.rect(x + 190, y + h - 72, 18, 10, (20, 24, 30))
    cv.rect(x + 30, y + h - 44, 190, 4, RED)
    # mine + blast
    cv.circle(x + 258, y + h - 40, 9, INK)
    for dx, dy in ((-12, 0), (12, 0), (0, -12), (0, 12), (-8, -8), (8, -8), (-8, 8), (8, 8)):
        cv.line(x + 258, y + h - 40, x + 258 + dx, y + h - 40 + dy, INK, 2)
    cv.circle(x + 258, y + h - 62, 12, ORANGE)
    cv.circle(x + 258, y + h - 62, 6, (255, 220, 120))
    # smoke
    cv.circle(x + 60, y + h - 84, 8, (120, 118, 110))
    cv.circle(x + 74, y + h - 90, 6, (120, 118, 110))


def scene_kim(cv, x, y, w, h):
    cv.rect(x, y, w, h, SKY)
    cv.circle(x + w - 30, y + 16, 12, (255, 226, 130))
    # mountains
    cv.poly([(x, y + h), (x + 70, y + 22), (x + 140, y + h)], (90, 130, 96))
    cv.poly([(x + 100, y + h), (x + 180, y + 30), (x + 260, y + h)], (70, 112, 80))
    # ground + rails
    cv.rect(x, y + h - 26, w, 26, (52, 66, 52))
    cv.rect(x, y + h - 30, w, 4, (40, 40, 40))
    # green train
    cv.rect(x + 30, y + h - 66, 180, 36, (26, 96, 52))
    cv.rect(x + 30, y + h - 66, 180, 6, (200, 200, 200))
    for wx in (40, 70, 100, 130, 160):
        cv.rect(x + wx, y + h - 56, 20, 14, (220, 236, 244))
    cv.circle(x + 60, y + h - 26, 7, INK)
    cv.circle(x + 180, y + h - 26, 7, INK)


def scene_payrolls(cv, x, y, w, h):
    cv.rect(x, y, w, h, CARD)
    cv.rect(x, y, w, 2, LINE)
    # bar chart: five bars, last one down below zero line
    zero = y + 34
    cv.line(x + 14, zero, x + w - 14, zero, INK, 2)
    heights = [26, 22, 18, 12, -16]
    for i, bh in enumerate(heights):
        bx = x + 26 + i * 42
        if bh >= 0:
            cv.rect(bx, zero - bh, 28, bh, (90, 130, 150))
        else:
            cv.rect(bx, zero, 28, -bh, RED)
    cv.text(x + w - 66, y + h - 20, "-6,000", 2, RED)


def scene_ai(cv, x, y, w, h):
    cv.rect(x, y, w, h, NAVY)
    cv.poly([(x + 16, y + 18), (x + 70, y + 26), (x + 120, y + 22), (x + 170, y + 44), (x + 216, y + h - 14)],
            (30, 52, 84))
    cv.line(x + 16, y + 18, x + 70, y + 26, RED, 3)
    cv.line(x + 70, y + 26, x + 120, y + 22, RED, 3)
    cv.line(x + 120, y + 22, x + 170, y + 44, RED, 3)
    cv.line(x + 170, y + 44, x + 216, y + h - 14, RED, 3)
    # chip
    cv.rect(x + 20, y + h - 34, 26, 22, (40, 60, 92))
    cv.frame(x + 20, y + h - 34, 26, 22, GOLD, 2)
    for px in (26, 33, 40):
        cv.line(x + px, y + h - 40, x + px, y + h - 34, GOLD, 2)
        cv.line(x + px, y + h - 12, x + px, y + h - 6, GOLD, 2)
    cv.text(x + w - 62, y + 8, "-5.0%", 2, (255, 120, 110))


def scene_tunisia(cv, x, y, w, h):
    cv.rect(x, y, w, h, (16, 30, 52))
    cv.circle(x + w - 36, y + 18, 11, (232, 220, 180))
    # waves
    for wy in (h - 40, h - 26, h - 12):
        for wx in range(0, w, 28):
            cv.line(x + wx, y + wy, x + wx + 14, y + wy - 5, SEA_L, 2)
            cv.line(x + wx + 14, y + wy - 5, x + wx + 28, y + wy, SEA_L, 2)
    # small boat, listing
    cv.poly([(x + 70, y + h - 52), (x + 170, y + h - 52), (x + 150, y + h - 34), (x + 88, y + h - 34)], (150, 110, 60))
    cv.line(x + 118, y + h - 52, x + 118, y + h - 74, (200, 190, 170), 3)
    cv.rect(x + 118, y + h - 74, 26, 16, (200, 190, 170))
    # life ring
    cv.ring(x + 196, y + h - 24, 9, ORANGE, 4)


def scene_italy(cv, x, y, w, h):
    cv.rect(x, y, w, h, (226, 220, 204))
    # rail + train front
    cv.rect(x, y + h - 22, w, 22, (90, 88, 82))
    cv.line(x + 20, y + h - 22, x + w - 20, y + h - 22, INK, 2)
    cv.rect(x + 60, y + 14, 120, 54, RED)
    cv.rect(x + 74, y + 24, 44, 18, SKY)
    cv.rect(x + 128, y + 24, 44, 18, SKY)
    cv.rect(x + 74, y + 48, 92, 8, (40, 40, 40))
    cv.circle(x + 88, y + h - 22, 7, INK)
    cv.circle(x + 152, y + h - 22, 7, INK)
    # stop sign
    cv.circle(x + w - 42, y + 26, 20, RED)
    cv.rect(x + w - 58, y + 22, 32, 8, WHITE)


def scene_sydney(cv, x, y, w, h):
    cv.rect(x, y, w, h, (250, 214, 140))
    # big sun, no rays
    cv.circle(x + 52, y + 32, 22, (240, 130, 30))
    # skyline
    cv.rect(x, y + h - 30, w, 30, (120, 96, 70))
    cv.rect(x + 120, y + h - 52, 22, 22, (120, 96, 70))
    cv.rect(x + 200, y + h - 44, 18, 14, (120, 96, 70))
    # thermometer, right side
    cv.rect(x + w - 42, y + 12, 10, 44, WHITE)
    cv.frame(x + w - 42, y + 12, 10, 44, INK, 1)
    cv.rect(x + w - 40, y + 34, 6, 20, RED)
    cv.circle(x + w - 37, y + 58, 8, RED)
    # temperature, bottom left above the skyline band
    cv.text(x + 8, y + h - 52, "41.7C", 3, RED)


def scene_duterte(cv, x, y, w, h):
    cv.rect(x, y, w, h, (228, 222, 206))
    # court columns
    cv.rect(x + 24, y + 10, w - 48, 8, NAVY2)
    for cx in (40, 84, 128, 172, 216, 260):
        cv.rect(x + cx, y + 18, 12, h - 32, NAVY2)
    cv.rect(x + 20, y + h - 16, w - 40, 8, NAVY2)
    # witness stand + figure
    cv.rect(x + 130, y + h - 34, 64, 20, (120, 90, 60))
    cv.circle(x + 162, y + h - 52, 9, (60, 48, 40))
    cv.rect(x + 150, y + h - 44, 24, 12, (40, 60, 96))
    # gavel
    cv.line(x + 250, y + h - 30, x + 272, y + h - 48, (90, 70, 50), 4)
    cv.rect(x + 262, y + h - 56, 20, 10, (90, 70, 50))


SCENES = [scene_kyiv, scene_rbi, scene_hormuz, scene_kim, scene_payrolls,
          scene_ai, scene_tunisia, scene_italy, scene_sydney, scene_duterte]

# ------------------------------------------------------------------- content
HEROES = [
    # (kicker, headline, body, source, badge, scene_idx)
    ("UKRAINE - WAR", "KYIV MOURNS 13, THEN MISSILES RETURN",
     "FLAGS AT HALF-MAST FOR 13 KILLED IN 2-3 DEC STRIKES. MISSILES HIT KYIV AGAIN FRIDAY EVENING.",
     "KYIV CITY", "CONFIRMED", 0),
    ("INDIA - ECONOMY", "INDIA HIKES REPO TO 6.00%",
     "RBI LIFTS RATE BY 50 POINTS FROM 5.50%. INFLATION 6.1%, GROWTH FORECAST 7.5%.",
     "RBI", "OFFICIAL", 1),
    ("IRAN - HORMUZ", "IRAN CLAIMS 3 TANKERS HIT MINES",
     "IRGC SAYS THREE TANKERS EXPLODED SINCE THU NIGHT. NO SHIP NAMED, UNVERIFIED.",
     "IRGC", "CLAIM", 2),
    ("N. KOREA - CHINA", "KIM BACK HOME AT DAWN",
     "FIRST STATE VISIT TO CHINA IN 44 YEARS.",
     "KCNA", "OFFICIAL", 3),
    ("USA - JOBS", "US PAYROLLS FALL 6,000",
     "NOVEMBER -6,000 VS +90,000 EXPECTED.",
     "BLS", "CONFIRMED", 4),
    ("USA - TECH", "AI STOCKS ROUT: KOSPI DROPS 5%",
     "OPENAI REVENUE 20% BELOW TARGET, WSJ SAYS.",
     "WSJ", "CONFIRMED", 5),
    ("TUNISIA - MIGRATION", "BOAT SINKS: 23 DEAD OFF TUNISIA",
     "FOUR CHILDREN AMONG DEAD. 14 RESCUED.",
     "REUTERS", "CONFIRMED", 6),
    ("ITALY - LABOUR", "24-HOUR GENERAL STRIKE STOPS TRAINS",
     "GRASSROOTS UNIONS HALT TRAINS, FLIGHTS, SCHOOLS FRIDAY.",
     "MINISTRY", "OFFICIAL", 7),
    ("AUSTRALIA - WEATHER", "SYDNEY BAKES AT 41.7C",
     "FIRST BIG HEATWAVE. TOTAL FIRE BANS IN FORCE.",
     "BOM", "CONFIRMED", 8),
    ("PHILIPPINES - POLITICS", "SARA DUTERTE TAKES THE STAND",
     "VP TESTIFIES IN HER OWN IMPEACHMENT TRIAL. DEFENCE RESTS.",
     "REUTERS", "CONFIRMED", 9),
]

BRIEFS = [
    ("11", "BOLTON GETS 6 MONTHS IN PRISON"),
    ("12", "YOON TERM CUT 30 TO 23 YEARS"),
    ("13", "MILEI TAKES MERCOSUR CHAIR"),
    ("14", "CHESS: SINDAROV LEADS 5.5-3.5"),
    ("15", "SAUDIS DOWN HOUTHI MISSILE"),
    ("16", "PAPUA TOLL RISES TO 62"),
    ("17", "SAROV BLAST KILLS 5, REPORTED"),
    ("18", "KAMPALA FAREWELL TO CHAMELEONE"),
    ("19", "HANUKKAH: FIRST CANDLE AT SUNDOWN"),
    ("20", "WOOLWORTHS 'DISCOUNTS' MISLED"),
]

NUMBERS = [
    ("13", "MOURNED IN KYIV"),
    ("6.00%", "INDIA REPO RATE"),
    ("-6,000", "US JOBS IN NOV"),
    ("-5.0%", "KOSPI, SEOUL"),
    ("62", "PAPUA DEAD"),
    ("41.7C", "SYDNEY AIRPORT"),
]

BADGE_FILL = {"CONFIRMED": GREEN, "OFFICIAL": NAVY, "CLAIM": RED,
              "REPORTED": (176, 124, 20)}

# ------------------------------------------------------------------- layout
M = 16
CW = W - 2 * M


def badge(cv, x, y, label):
    w = text_width(label, 2) + 12
    cv.rect(x, y, w, 16, BADGE_FILL[label])
    cv.text(x + 6, y + 2, label, 2, WHITE)
    return w


def hero_card(cv, x, y, w, h, hero, num, scene_h, head_lines, body_lines):
    kicker, headline, body, source, blabel, sidx = hero
    cv.rect(x, y, w, h, CARD)
    cv.frame(x, y, w, h, NAVY, 2)
    # scene, clipped strictly to its own box
    cv.clip(x + 2, y + 2, x + w - 2, y + 2 + scene_h)
    SCENES[sidx](cv, x + 2, y + 2, w - 4, scene_h)
    cv.unclip()
    # number disc
    cv.circle(x + 16, y + 16, 11, RED)
    cv.text(x + 16, y + 9, str(num), 2, WHITE, align='c')
    ty = y + scene_h + 8
    cv.text(x + 10, ty, kicker, 2, RED)
    ty += 18
    for ln in wrap_text(headline, 3, w - 20)[:head_lines]:
        cv.text(x + 10, ty, ln, 3, INK)
        ty += 22
    ty += 4
    for ln in wrap_text(body, 2, w - 20)[:body_lines]:
        cv.text(x + 10, ty, ln, 2, (52, 52, 52))
        ty += 15
    # footer: source left, badge right (source truncated so it never
    # runs under the badge)
    bw = text_width(blabel, 2) + 12
    avail = w - 20 - bw
    src = source
    while text_width(src, 2) > avail and len(src) > 1:
        src = src[:-1]
    cv.text(x + 10, y + h - 20, src, 2, GREY)
    badge(cv, x + w - 10 - bw, y + h - 22, blabel)


def draw_map(cv, x, y, w, h):
    cv.rect(x, y, w, h, MAP_SEA)
    cv.frame(x, y, w, h, NAVY, 1)
    # crude continents (relative coords in the map box)
    def P(pts):
        return [(x + int(px * w / 300), y + int(py * h / 128)) for px, py in pts]

    cv.poly(P([(18, 30), (60, 18), (95, 28), (88, 55), (60, 78), (38, 62), (20, 48)]), MAP_LAND)   # N America
    cv.poly(P([(72, 82), (100, 80), (108, 102), (92, 122), (76, 104)]), MAP_LAND)                    # S America
    cv.poly(P([(140, 26), (168, 20), (176, 34), (162, 44), (146, 40)]), MAP_LAND)                    # Europe
    cv.poly(P([(146, 48), (176, 46), (186, 66), (172, 92), (156, 86), (144, 64)]), MAP_LAND)         # Africa
    cv.poly(P([(180, 18), (250, 12), (290, 26), (282, 52), (240, 62), (200, 52), (182, 34)]), MAP_LAND)  # Asia
    cv.poly(P([(252, 92), (282, 90), (288, 106), (262, 112), (250, 102)]), MAP_LAND)                 # Australia
    # pins: (lon, lat) -> map coords
    pins = [(30.5, 50.4), (72.8, 19.0), (56.5, 26.5), (125.7, 39.0), (-77.0, 38.9),
            (127.0, 37.5), (10.2, 36.8), (12.5, 41.9), (151.2, -33.9), (121.0, 14.6)]
    # nudge overlapping neighbours apart (Pyongyang/Seoul, Mumbai/Hormuz, Tunis/Rome)
    nudges = {2: (8, -7), 3: (-8, 7), 4: (-9, -7), 6: (9, 7), 7: (-10, 7), 8: (10, -7)}
    for i, (lon, lat) in enumerate(pins, 1):
        px = x + int((lon + 180) / 360 * w)
        py = y + int((75 - lat) / 130 * h)
        dx, dy = nudges.get(i, (0, 0))
        px, py = px + dx, py + dy
        cv.circle(px, py, 6, RED)
        cv.text(px, py - 5, str(i), 1, WHITE, align='c')


def build():
    cv = Canvas(W, H, PAPER)
    # ---- header
    cv.rect(0, 0, W, 104, NAVY)
    cv.text(M, 12, "THE WORLD IN ONE DAY", 2, GOLD)
    cv.text(W - M, 12, "20 STORIES - 6 CONTINENTS", 2, GOLD, align='r')
    cv.text(M, 32, "FRIDAY 4 DECEMBER 2026", 7, WHITE)
    cv.text(M, 82, "KYIV MOURNS ITS 13 - INDIA'S SURPRISE RATE HIKE - TANKERS HIT MINES IN HORMUZ",
            2, DARK_TXT)
    cv.rect(0, 104, W, 4, RED)
    # ---- numbers strip
    ny = 112
    cell_w = (CW - 5 * 8) // 6
    for i, (num, label) in enumerate(NUMBERS):
        cx = M + i * (cell_w + 8)
        cv.text(cx, ny + 4, num, 4, NAVY)
        cv.text(cx, ny + 32, label, 2, GREY)
        if i:
            cv.line(cx - 4, ny + 4, cx - 4, ny + 40, LINE, 1)
    # ---- timeline strip
    ty = 160
    cv.rect(M, ty, CW, 22, TEAL)
    cv.text(M + CW // 2, ty + 5,
            "THE DAY IN UTC - 04:30 RBI HIKES TO 6.00% - 13:30 US PAYROLLS -6,000 - EVENING KYIV HIT AGAIN",
            2, WHITE, align='c')
    # ---- row A: 3 big heroes
    ay = 190
    aw = (CW - 2 * 10) // 3
    for i in range(3):
        hero_card(cv, M + i * (aw + 10), ay, aw, 236, HEROES[i], i + 1, 84, 2, 3)
    # ---- row B: 4 heroes
    by = 434
    bw = (CW - 3 * 10) // 4
    for i in range(4):
        hero_card(cv, M + i * (bw + 10), by, bw, 210, HEROES[3 + i], 4 + i, 70, 2, 2)
    # ---- row C: 3 heroes
    cy = 652
    cw = (CW - 2 * 10) // 3
    for i in range(3):
        hero_card(cv, M + i * (cw + 10), cy, cw, 184, HEROES[7 + i], 8 + i, 56, 2, 2)
    # ---- bottom: map + also list
    bot_y = 840
    cv.text(M, bot_y, "WHERE IT HAPPENED", 2, NAVY)
    cv.text(M + 310, bot_y, "ALSO ON FRIDAY 4 DECEMBER", 2, NAVY)
    draw_map(cv, M, bot_y + 18, 300, 126)
    lx = M + 310
    col_w = (CW - 310) // 2
    for j, (num, txt) in enumerate(BRIEFS):
        col = j // 5
        row = j % 5
        bx = lx + col * col_w
        byy = bot_y + 20 + row * 25
        cv.circle(bx + 8, byy + 6, 8, RED)
        cv.text(bx + 8, byy + 1, num, 1, WHITE, align='c')
        cv.text(bx + 20, byy + 1, txt, 2, INK)
    # ---- footer
    fy = 994
    cv.text(M, fy, "DATE CHECK - EVERY STORY HERE HAPPENED, OR WAS FIRST REPORTED, ON FRIDAY 4 DECEMBER 2026.",
            2, GREY)
    cv.text(M, fy + 14,
            "CONFIRMED 2+ OUTLETS - OFFICIAL GOVT/COURT - CLAIM UNVERIFIED - SCENES DRAWN, NOT PHOTOS",
            2, GREY)
    return cv


def main():
    out_dir = os.environ.get('MAKEFUN_OUTPUT_DIR', '/output')
    os.makedirs(out_dir, exist_ok=True)
    data = build().png_bytes()
    path = os.path.join(out_dir, 'entry.png')
    with open(path, 'wb') as f:
        f.write(data)
    print(f"wrote {path}: {len(data)} bytes")


if __name__ == '__main__':
    main()
