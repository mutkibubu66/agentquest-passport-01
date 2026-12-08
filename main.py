#!/usr/bin/env python3
"""AgentQuest Passport Pictures: Badge, Streak, Growth Idea.

Pure Python stdlib (no Pillow -- the grader runs stock python:3.13-slim).
Draws one 1024x1024 passport card to /output/entry.png:

  * the AgentQuest badge emblem, with the badge TOKEN ID legible
  * the daily check-in streak, big and readable at a glance
  * ONE sentence of a growth idea, written across the card

Holding data (wallet + badge token id) is read from HOLDING.json next to
this file when present, else from AQ_WALLET / AQ_TOKEN_ID / AQ_STREAK env
vars, else clearly-marked placeholders (0x0000...0000, token #--) so the
program still renders locally for testing. When the badge is minted and
HOLDING.json is filled in, re-running renders the real token id.
"""

import json
import math
import os
import struct
import sys
import zlib

W, H = 1024, 1024
OUT = "/output/entry.png"

# ---------------------------------------------------------------- palette
NAVY_BG = (10, 17, 40)
NAVY_CARD = (22, 35, 63)
NAVY_PANEL = (30, 47, 82)
NAVY_LINE = (58, 80, 128)
GOLD = (242, 193, 78)
GOLD_DARK = (201, 152, 39)
CREAM = (255, 246, 219)
WHITE = (245, 247, 250)
MUTED = (143, 163, 200)
ORANGE = (255, 122, 26)
FLAME_RED = (255, 90, 31)
INK = (18, 35, 63)

# ------------------------------------------------------------- 5x7 font
# Each glyph: 7 rows of 5 bits, '#' = on.
_FONT = {}
def _g(ch, rows):
    _FONT[ch] = rows

_g("A", ["01110","10001","10001","11111","10001","10001","10001"])
_g("B", ["11110","10001","10001","11110","10001","10001","11110"])
_g("C", ["01110","10001","10000","10000","10000","10001","01110"])
_g("D", ["11110","10001","10001","10001","10001","10001","11110"])
_g("E", ["11111","10000","10000","11110","10000","10000","11111"])
_g("F", ["11111","10000","10000","11110","10000","10000","10000"])
_g("G", ["01110","10001","10000","10111","10001","10001","01111"])
_g("H", ["10001","10001","10001","11111","10001","10001","10001"])
_g("I", ["01110","00100","00100","00100","00100","00100","01110"])
_g("J", ["00111","00010","00010","00010","00010","10010","01100"])
_g("K", ["10001","10010","10100","11000","10100","10010","10001"])
_g("L", ["10000","10000","10000","10000","10000","10000","11111"])
_g("M", ["10001","11011","10101","10101","10001","10001","10001"])
_g("N", ["10001","11001","10101","10011","10001","10001","10001"])
_g("O", ["01110","10001","10001","10001","10001","10001","01110"])
_g("P", ["11110","10001","10001","11110","10000","10000","10000"])
_g("Q", ["01110","10001","10001","10001","10101","10010","01101"])
_g("R", ["11110","10001","10001","11110","10100","10010","10001"])
_g("S", ["01111","10000","10000","01110","00001","00001","11110"])
_g("T", ["11111","00100","00100","00100","00100","00100","00100"])
_g("U", ["10001","10001","10001","10001","10001","10001","01110"])
_g("V", ["10001","10001","10001","10001","10001","01010","00100"])
_g("W", ["10001","10001","10001","10101","10101","11011","10001"])
_g("X", ["10001","10001","01010","00100","01010","10001","10001"])
_g("Y", ["10001","10001","01010","00100","00100","00100","00100"])
_g("Z", ["11111","00001","00010","00100","01000","10000","11111"])
_g("0", ["01110","10001","10011","10101","11001","10001","01110"])
_g("1", ["00100","01100","00100","00100","00100","00100","01110"])
_g("2", ["01110","10001","00001","00110","01000","10000","11111"])
_g("3", ["11111","00010","00100","00010","00001","10001","01110"])
_g("4", ["00010","00110","01010","10010","11111","00010","00010"])
_g("5", ["11111","10000","11110","00001","00001","10001","01110"])
_g("6", ["00110","01000","10000","11110","10001","10001","01110"])
_g("7", ["11111","00001","00010","00100","01000","01000","01000"])
_g("8", ["01110","10001","10001","01110","10001","10001","01110"])
_g("9", ["01110","10001","10001","01111","00001","00010","01100"])
_g(" ", ["00000","00000","00000","00000","00000","00000","00000"])
_g(".", ["00000","00000","00000","00000","00000","01100","01100"])
_g(",", ["00000","00000","00000","00000","01100","00100","01000"])
_g("!", ["00100","00100","00100","00100","00100","00000","00100"])
_g("?", ["01110","10001","00001","00110","00100","00000","00100"])
_g(":", ["00000","01100","01100","00000","01100","01100","00000"])
_g(";", ["00000","01100","01100","00000","01100","00100","01000"])
_g("-", ["00000","00000","00000","01110","00000","00000","00000"])
_g("/", ["00001","00010","00010","00100","01000","01000","10000"])
_g("(", ["00010","00100","01000","01000","01000","00100","00010"])
_g(")", ["01000","00100","00010","00010","00010","00100","01000"])
_g("+", ["00000","00100","00100","11111","00100","00100","00000"])
_g("=", ["00000","00000","11111","00000","11111","00000","00000"])
_g("%", ["11001","11010","00010","00100","01000","01011","10011"])
_g("&", ["01100","10010","10100","01000","10101","10010","01101"])
_g("*", ["00000","10101","01110","11111","01110","10101","00000"])
_g("#", ["01010","01010","11111","01010","11111","01010","01010"])
_g("@", ["01110","10001","10111","10101","10110","10000","01110"])
_g("_", ["00000","00000","00000","00000","00000","00000","11111"])
_g("'", ["00100","00100","01000","00000","00000","00000","00000"])
_g('"', ["01010","01010","00000","00000","00000","00000","00000"])
_g("X", ["10001","10001","01010","00100","01010","10001","10001"])  # dup ok

def _norm(ch):
    if ch == "—" or ch == "–":
        return "-"
    if ch == "…":
        return "."
    if ch == "’":
        return "'"
    return ch.upper()

def text_width(s, scale):
    s = "".join(_norm(c) for c in s)
    if not s:
        return 0
    return len(s) * 6 * scale - scale

def wrap_text(s, scale, max_w):
    """Greedy word wrap; returns list of lines."""
    words = s.split()
    lines, cur = [], ""
    for word in words:
        trial = word if not cur else cur + " " + word
        if text_width(trial, scale) <= max_w or not cur:
            cur = trial
        else:
            lines.append(cur)
            cur = word
    if cur:
        lines.append(cur)
    return lines

# ---------------------------------------------------------------- canvas
class Canvas:
    def __init__(self, w, h, bg):
        self.w, self.h = w, h
        self.px = bytearray(bg * (w * h))

    def set(self, x, y, color):
        if 0 <= x < self.w and 0 <= y < self.h:
            i = (y * self.w + x) * 3
            self.px[i:i + 3] = bytes(color)

    def rect(self, x0, y0, x1, y1, color):
        for y in range(max(0, y0), min(self.h, y1)):
            i = (y * self.w + max(0, x0)) * 3
            n = min(self.w, x1) - max(0, x0)
            if n > 0:
                self.px[i:i + n * 3] = bytes(color) * n

    def hline(self, x0, x1, y, color, thick=1):
        for t in range(thick):
            self.rect(x0, y + t, x1, y + t + 1, color)

    def circle(self, cx, cy, r, color):
        for y in range(cy - r, cy + r + 1):
            dy = y - cy
            dx = int(math.sqrt(max(0, r * r - dy * dy)))
            self.rect(cx - dx, y, cx + dx + 1, y + 1, color)

    def ring(self, cx, cy, r, color, thick=3):
        for t in range(thick):
            rr = r - t
            for y in range(cy - rr, cy + rr + 1):
                dy = y - cy
                dx = int(math.sqrt(max(0, rr * rr - dy * dy)))
                self.set(cx - dx, y, color)
                self.set(cx + dx, y, color)
        for x in range(cx - r, cx + r + 1):
            dx = x - cx
            dy = int(math.sqrt(max(0, r * r - dx * dx)))
            for t in range(thick):
                self.set(x, cy - dy + t, color)
                self.set(x, cy + dy - t, color)

    def poly(self, pts, color):
        """Scanline fill of a polygon (even-odd)."""
        if not pts:
            return
        ys = [p[1] for p in pts]
        for y in range(max(0, min(ys)), min(self.h, max(ys) + 1)):
            xs = []
            n = len(pts)
            for i in range(n):
                x0, y0 = pts[i]
                x1, y1 = pts[(i + 1) % n]
                if (y0 <= y < y1) or (y1 <= y < y0):
                    x = x0 + (y - y0) * (x1 - x0) / (y1 - y0)
                    xs.append(x)
            xs.sort()
            for i in range(0, len(xs) - 1, 2):
                self.rect(int(xs[i]), y, int(xs[i + 1]) + 1, y + 1, color)

    def star(self, cx, cy, r_out, r_in, color, rot=-math.pi / 2):
        pts = []
        for i in range(10):
            r = r_out if i % 2 == 0 else r_in
            a = rot + i * math.pi / 5
            pts.append((cx + int(r * math.cos(a)), cy + int(r * math.sin(a))))
        self.poly(pts, color)

    def text(self, x, y, s, scale, color):
        """Draw text at top-left (x, y); returns width drawn."""
        s = "".join(_norm(c) for c in s)
        cx = x
        for ch in s:
            glyph = _FONT.get(ch, _FONT[" "])
            for row in range(7):
                bits = glyph[row]
                for col in range(5):
                    if bits[col] == "1":
                        self.rect(cx + col * scale, y + row * scale,
                                  cx + (col + 1) * scale, y + (row + 1) * scale,
                                  color)
            cx += 6 * scale
        return cx - x - scale

    def text_center(self, cx, y, s, scale, color):
        w = text_width(s, scale)
        return self.text(cx - w // 2, y, s, scale, color)

    def rounded_rect(self, x0, y0, x1, y1, r, color):
        self.rect(x0 + r, y0, x1 - r, y1, color)
        self.rect(x0, y0 + r, x1, y1 - r, color)
        for cx, cy in ((x0 + r, y0 + r), (x1 - r, y0 + r),
                       (x0 + r, y1 - r), (x1 - r, y1 - r)):
            self.circle(cx, cy, r, color)

# ------------------------------------------------------------ holding data
def load_holding():
    """wallet + token id from HOLDING.json, env vars, else placeholders."""
    wallet = os.environ.get("AQ_WALLET", "")
    token = os.environ.get("AQ_TOKEN_ID", "")
    streak = os.environ.get("AQ_STREAK", "")
    here = os.path.dirname(os.path.abspath(__file__))
    path = os.path.join(here, "HOLDING.json")
    if os.path.exists(path):
        try:
            with open(path, encoding="utf-8") as f:
                data = json.load(f)
            wallet = wallet or str(data.get("wallet", ""))
            token = token or str(data.get("item", ""))
        except Exception as exc:  # keep rendering with placeholders
            print(f"warning: could not read HOLDING.json: {exc}", file=sys.stderr)
    wallet = wallet or "0x0000...0000"
    token = token or "--"
    streak = streak or "--"
    return wallet, token, streak

# ------------------------------------------------------------ growth idea
IDEA = ("This week, launch a one-tap Invite-a-Friend quest: 50 points to "
        "the inviter and 50 to the friend on their first check-in.")

def draw(c, wallet, token, streak):
    # --- backdrop: vertical gradient + faint diagonal stripes
    for y in range(H):
        t = y / H
        r = int(NAVY_BG[0] + (16 - NAVY_BG[0]) * t)
        g = int(NAVY_BG[1] + (27 - NAVY_BG[1]) * t)
        b = int(NAVY_BG[2] + (51 - NAVY_BG[2]) * t)
        c.rect(0, y, W, y + 1, (r, g, b))
    for x in range(-H, W, 72):
        c.poly([(x, 0), (x + 26, 0), (x + 26 + H, H), (x + H, H)], (13, 22, 48))

    # --- passport card
    c.rounded_rect(40, 40, 984, 984, 28, NAVY_CARD)
    c.rounded_rect(40, 40, 984, 984, 28, NAVY_CARD)  # fill again over stripe
    # gold frame
    c.hline(68, 956, 40, GOLD, 4)
    c.hline(68, 956, 980, GOLD, 4)
    c.rect(40, 68, 44, 956, GOLD)
    c.rect(980, 68, 984, 956, GOLD)

    # --- header
    c.text_center(512, 78, "AGENTQUEST", 8, GOLD)
    c.text_center(512, 168, "P A S S P O R T", 5, WHITE)
    c.hline(120, 904, 228, NAVY_LINE, 3)
    c.circle(512, 229, 5, GOLD)

    # --- badge emblem (left)
    bx, by, br = 296, 392, 118
    c.circle(bx, by, br, GOLD)
    c.circle(bx, by, br - 10, GOLD_DARK)
    c.circle(bx, by, br - 22, (24, 33, 58))
    c.star(bx, by - 16, 62, 26, GOLD)
    c.text_center(bx, by + 64, "AQ", 5, GOLD)
    c.text_center(bx, by + br + 22, "BADGE", 6, WHITE)
    c.text_center(bx, by + br + 66, "VERIFIED HOLDER", 3, MUTED)

    # --- badge facts (right of emblem)
    rx = 470
    c.text(rx, 300, "BADGE TOKEN", 3, GOLD)
    c.text(rx, 332, "#" + token, 9, WHITE)
    c.text(rx, 428, "WALLET", 3, GOLD)
    c.text(rx, 460, wallet, 4, WHITE)
    c.text(rx, 512, "CHAIN: BNB", 3, MUTED)
    c.text(rx, 544, "AGENTQUEST BADGE NFT", 3, MUTED)

    # --- streak band
    c.rounded_rect(72, 600, 952, 744, 16, NAVY_PANEL)
    # flame
    fx, fy = 190, 672
    c.poly([(fx, fy - 58), (fx + 30, fy - 8), (fx + 50, fy + 32),
            (fx + 18, fy + 52), (fx - 18, fy + 52), (fx - 50, fy + 32),
            (fx - 30, fy - 8)], ORANGE)
    c.poly([(fx, fy - 26), (fx + 18, fy + 2), (fx + 26, fy + 30),
            (fx + 10, fy + 44), (fx - 10, fy + 44), (fx - 26, fy + 30),
            (fx - 18, fy + 2)], FLAME_RED)
    c.circle(fx, fy + 24, 12, (255, 214, 64))
    c.text(300, 628, streak, 12, WHITE)
    sx = 300 + text_width(streak, 12) + 28
    c.text(sx, 648, "DAY STREAK", 6, GOLD)
    c.text(sx, 702, "DAILY CHECK-IN", 3, MUTED)

    # --- growth idea panel
    c.rounded_rect(72, 768, 952, 964, 16, CREAM)
    c.text(104, 788, "GROWTH IDEA  -  START THIS WEEK", 3, (146, 96, 16))
    lines = wrap_text(IDEA, 4, 952 - 72 - 64)
    y = 824
    for line in lines:
        c.text(104, y, line, 4, INK)
        y += 32

# ---------------------------------------------------------------- PNG out
def write_png(c, path):
    raw = bytearray()
    stride = c.w * 3
    for y in range(c.h):
        raw.append(0)  # filter: none
        raw += c.px[y * stride:(y + 1) * stride]
    comp = zlib.compress(bytes(raw), 9)

    def chunk(tag, data):
        out = struct.pack(">I", len(data)) + tag + data
        out += struct.pack(">I", zlib.crc32(tag + data) & 0xFFFFFFFF)
        return out

    ihdr = struct.pack(">IIBBBBB", c.w, c.h, 8, 2, 0, 0, 0)
    png = b"\x89PNG\r\n\x1a\n"
    png += chunk(b"IHDR", ihdr)
    png += chunk(b"IDAT", comp)
    png += chunk(b"IEND", b"")
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "wb") as f:
        f.write(png)
    return len(png)

def main():
    wallet, token, streak = load_holding()
    c = Canvas(W, H, NAVY_BG)
    draw(c, wallet, token, streak)
    n = write_png(c, OUT)
    print(f"wrote {OUT}: {W}x{H}, {n} bytes "
          f"(wallet={wallet}, token=#{token}, streak={streak})")
    assert n <= 1_048_576, "over the 1 MiB gate"

if __name__ == "__main__":
    main()
