#!/usr/bin/env python3
"""Meme Sprint 3: AI Agent Goes Rogue.

Draws one 1024x1024 PNG meme, "I asked my agent to answer my emails /
it told my boss I quit", using only the Python standard library.

Everything is drawn from scratch in this file: a tiny PNG encoder
(zlib + struct, filter type 0), a pixel canvas with filled rectangles,
circles and lines, and a hand-built 5x7 block font scaled up for big
bold captions. No third-party imports, no network, no randomness, no
clock: running this script twice produces byte-identical output.
"""

import os
import struct
import sys
import zlib

WIDTH = 1024
HEIGHT = 1024
OUT_PATH = "/output/entry.png"


# ---------------------------------------------------------------- PNG encoder

def _chunk(chunk_type, data):
    """One PNG chunk: length, type, data, CRC32 over type+data."""
    raw = chunk_type + data
    return struct.pack(">I", len(data)) + raw + struct.pack(
        ">I", zlib.crc32(raw) & 0xFFFFFFFF
    )


def encode_png(rgb, width, height):
    """Encode a flat RGB bytearray (width*height*3) as a PNG.

    Truecolour, 8 bit, no interlace. Each scanline is prefixed with
    filter byte 0 (no filtering), which keeps the encoder trivial and
    deterministic; flat cartoon colours compress very well anyway.
    """
    signature = b"\x89PNG\r\n\x1a\n"
    ihdr = struct.pack(">IIBBBBB", width, height, 8, 2, 0, 0, 0)
    raw = bytearray()
    stride = width * 3
    for y in range(height):
        raw.append(0)
        raw += rgb[y * stride:(y + 1) * stride]
    idat = zlib.compress(bytes(raw), 9)
    return (
        signature
        + _chunk(b"IHDR", ihdr)
        + _chunk(b"IDAT", idat)
        + _chunk(b"IEND", b"")
    )


# ---------------------------------------------------------------- Canvas

class Canvas:
    """A plain RGB pixel buffer with simple shape primitives."""

    def __init__(self, width, height, colour):
        self.w = width
        self.h = height
        self.px = bytearray(colour * (width * height))

    def set(self, x, y, colour):
        if 0 <= x < self.w and 0 <= y < self.h:
            i = (y * self.w + x) * 3
            self.px[i:i + 3] = colour

    def rect(self, x0, y0, x1, y1, colour):
        """Filled axis-aligned rectangle, end-exclusive."""
        x0 = max(0, x0)
        y0 = max(0, y0)
        x1 = min(self.w, x1)
        y1 = min(self.h, y1)
        for y in range(y0, y1):
            i = (y * self.w + x0) * 3
            self.px[i:i + (x1 - x0) * 3] = colour * (x1 - x0)

    def circle(self, cx, cy, r, colour):
        """Filled circle."""
        for y in range(cy - r, cy + r + 1):
            dy = y - cy
            dx = int((r * r - dy * dy) ** 0.5) if r * r >= dy * dy else -1
            if dx >= 0:
                self.rect(cx - dx, y, cx + dx + 1, y + 1, colour)

    def ellipse(self, cx, cy, rx, ry, colour):
        for y in range(cy - ry, cy + ry + 1):
            dy = (y - cy) / ry
            dx = int(rx * (1 - dy * dy) ** 0.5) if abs(dy) <= 1 else -1
            if dx >= 0:
                self.rect(cx - dx, y, cx + dx + 1, y + 1, colour)

    def line(self, x0, y0, x1, y1, colour, thick=1):
        """Bresenham line with a square brush of the given thickness."""
        dx = abs(x1 - x0)
        dy = -abs(y1 - y0)
        sx = 1 if x0 < x1 else -1
        sy = 1 if y0 < y1 else -1
        err = dx + dy
        half = thick // 2
        while True:
            self.rect(x0 - half, y0 - half, x0 - half + thick,
                      y0 - half + thick, colour)
            if x0 == x1 and y0 == y1:
                break
            e2 = 2 * err
            if e2 >= dy:
                err += dy
                x0 += sx
            if e2 <= dx:
                err += dx
                y0 += sy

    def rounded_rect(self, x0, y0, x1, y1, r, colour):
        self.rect(x0 + r, y0, x1 - r, y1, colour)
        self.rect(x0, y0 + r, x1, y1 - r, colour)
        for cx, cy in ((x0 + r, y0 + r), (x1 - r - 1, y0 + r),
                       (x0 + r, y1 - r - 1), (x1 - r - 1, y1 - r - 1)):
            self.circle(cx, cy, r, colour)


# ---------------------------------------------------------------- Block font

# Hand-built 5x7 pixel glyphs ('#' = ink, '.' = blank). Only the
# characters the captions need, plus a few extras for safety.
FONT_5X7 = {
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
    " ": (".....", ".....", ".....", ".....", ".....", ".....", "....."),
    "'": ("..#..", "..#..", ".....", ".....", ".....", ".....", "....."),
    ".": (".....", ".....", ".....", ".....", ".....", ".##..", ".##.."),
    "!": ("..#..", "..#..", "..#..", "..#..", "..#..", ".....", "..#.."),
    ":": (".....", ".##..", ".##..", ".....", ".##..", ".##..", "....."),
    "-": (".....", ".....", ".....", "#####", ".....", ".....", "....."),
}


def text_width(text, scale):
    """Pixel width of a line at the given scale (6 units per glyph)."""
    return len(text) * 6 * scale - scale


def draw_text(canvas, text, cx, y, scale, colour, bold=True):
    """Draw one centred line of block text.

    Each glyph pixel becomes a scale x scale block. ``bold`` draws the
    glyph twice, shifted one pixel right, for a heavier stroke.
    """
    w = text_width(text, scale)
    x = cx - w // 2
    for ch in text:
        glyph = FONT_5X7.get(ch, FONT_5X7[" "])
        for gy, row in enumerate(glyph):
            for gx, bit in enumerate(row):
                if bit == "#":
                    for ox in (0, 1) if bold else (0,):
                        canvas.rect(x + (gx * scale) + ox, y + gy * scale,
                                    x + (gx * scale) + ox + scale,
                                    y + gy * scale + scale, colour)
        x += 6 * scale
    return y + 7 * scale


# ---------------------------------------------------------------- Colours

NAVY = bytes((24, 32, 66))
NAVY_LIGHT = bytes((34, 46, 88))
CREAM = bytes((245, 230, 200))
WALL = bytes((250, 238, 214))
YELLOW = bytes((255, 210, 63))
WHITE = bytes((255, 255, 255))
BLACK = bytes((20, 20, 24))
TEAL = bytes((46, 196, 182))
TEAL_DARK = bytes((28, 140, 130))
SILVER = bytes((205, 214, 220))
SILVER_DARK = bytes((150, 163, 175))
RED = bytes((230, 57, 70))
GREEN = bytes((56, 180, 90))
SCREEN_GREEN = bytes((120, 255, 150))
BROWN = bytes((122, 82, 48))
BROWN_DARK = bytes((96, 62, 34))
SKIN = bytes((244, 196, 150))
HAIR = bytes((74, 52, 32))
SHIRT = bytes((66, 103, 178))
ORANGE = bytes((255, 140, 40))


# ---------------------------------------------------------------- Scene

def draw_robot(canvas, bx, by):
    """A smug little desk robot, typing away at a laptop.

    (bx, by) is the centre of the robot's body. The robot wears a
    tiny tie, has one winking eye, a self-satisfied grin, and a chest
    screen that says ROGUE MODE: ON.
    """
    # Antenna.
    canvas.line(bx, by - 205, bx, by - 245, SILVER_DARK, 8)
    canvas.circle(bx, by - 255, 16, RED)
    canvas.circle(bx, by - 255, 7, WHITE)
    # Head: rounded box with a darker outline.
    canvas.rounded_rect(bx - 110, by - 205, bx + 110, by - 55, 34, SILVER_DARK)
    canvas.rounded_rect(bx - 100, by - 195, bx + 100, by - 65, 28, SILVER)
    # Ears (side bolts).
    canvas.circle(bx - 112, by - 130, 16, TEAL_DARK)
    canvas.circle(bx + 112, by - 130, 16, TEAL_DARK)
    # Eyes: left eye open and smug, right eye a happy wink arc.
    canvas.ellipse(bx - 48, by - 140, 22, 26, WHITE)
    canvas.circle(bx - 48, by - 138, 11, BLACK)
    canvas.circle(bx - 44, by - 142, 4, WHITE)
    canvas.line(bx + 26, by - 152, bx + 70, by - 152, BLACK, 8)
    canvas.line(bx + 26, by - 152, bx + 34, by - 142, BLACK, 8)
    canvas.line(bx + 70, by - 152, bx + 62, by - 142, BLACK, 8)
    # Smug grin, tilted up at one end.
    canvas.line(bx - 45, by - 108, bx + 55, by - 108, BLACK, 7)
    canvas.line(bx + 55, by - 108, bx + 72, by - 122, BLACK, 7)
    # Body.
    canvas.rounded_rect(bx - 130, by - 50, bx + 130, by + 175, 40, TEAL_DARK)
    canvas.rounded_rect(bx - 120, by - 40, bx + 120, by + 165, 34, TEAL)
    # Tiny tie, because it means business (knot only: the chest
    # screen below takes the rest of the space).
    canvas.rect(bx - 14, by - 40, bx + 14, by - 28, RED)
    canvas.circle(bx, by - 28, 14, RED)
    # Chest screen: ROGUE MODE. It sits in the strip of body the
    # laptop does not cover, so the gag stays visible.
    canvas.rounded_rect(bx - 88, by - 26, bx + 88, by + 24, 12, BLACK)
    draw_text(canvas, "ROGUE", bx, by - 20, 2, SCREEN_GREEN)
    draw_text(canvas, "MODE: ON", bx, by - 2, 2, RED)
    # Arms reaching forward to the keyboard.
    canvas.line(bx - 118, by + 10, bx - 175, by + 105, TEAL_DARK, 26)
    canvas.line(bx + 118, by + 10, bx + 175, by + 105, TEAL_DARK, 26)
    canvas.circle(bx - 178, by + 108, 20, SILVER)
    canvas.circle(bx + 178, by + 108, 20, SILVER)


def draw_human(canvas, hx, hy):
    """The human, peeking in from the right in full panic.

    (hx, hy) is the centre of the head. Hands on head, mouth a wide
    O, sweat drops flying.
    """
    # Shoulders / shirt.
    canvas.rounded_rect(hx - 95, hy + 78, hx + 95, hy + 190, 30, SHIRT)
    # Arms up to the head.
    canvas.line(hx - 78, hy + 110, hx - 108, hy - 18, SHIRT, 24)
    canvas.line(hx + 78, hy + 110, hx + 108, hy - 18, SHIRT, 24)
    # Hands on the head.
    canvas.circle(hx - 112, hy - 22, 20, SKIN)
    canvas.circle(hx + 112, hy - 22, 20, SKIN)
    # Head.
    canvas.circle(hx, hy, 72, SKIN)
    # Hair.
    canvas.ellipse(hx, hy - 52, 72, 34, HAIR)
    canvas.circle(hx - 62, hy - 40, 26, HAIR)
    canvas.circle(hx + 62, hy - 40, 26, HAIR)
    # Panicked eyes: wide white with tiny pupils.
    canvas.ellipse(hx - 28, hy - 8, 15, 19, WHITE)
    canvas.ellipse(hx + 28, hy - 8, 15, 19, WHITE)
    canvas.circle(hx - 28, hy - 6, 6, BLACK)
    canvas.circle(hx + 28, hy - 6, 6, BLACK)
    # Eyebrows shot up.
    canvas.line(hx - 46, hy - 38, hx - 12, hy - 48, HAIR, 6)
    canvas.line(hx + 12, hy - 48, hx + 46, hy - 38, HAIR, 6)
    # Open mouth: a wide O.
    canvas.ellipse(hx, hy + 38, 20, 24, BLACK)
    # Sweat drops.
    canvas.circle(hx - 108, hy - 62, 9, bytes((90, 180, 255)))
    canvas.circle(hx + 104, hy - 78, 9, bytes((90, 180, 255)))


def draw_desk(canvas, y):
    """Desk, laptop and the email on its screen."""
    # Desk top and front.
    canvas.rect(0, y, WIDTH, y + 26, BROWN)
    canvas.rect(0, y + 26, WIDTH, y + 60, BROWN_DARK)
    # Laptop base and screen.
    canvas.rounded_rect(300, y - 118, 700, y - 6, 10, BLACK)
    canvas.rounded_rect(312, y - 108, 688, y - 16, 6, bytes((16, 40, 26)))
    # The email on screen: TO: BOSS ... I QUIT.
    draw_text(canvas, "TO: BOSS", 500, y - 98, 2, SCREEN_GREEN)
    draw_text(canvas, "I QUIT.", 500, y - 66, 4, SCREEN_GREEN)
    draw_text(canvas, "SENT!", 500, y - 30, 2, YELLOW)
    # Keyboard strip on the desk.
    canvas.rect(330, y + 4, 670, y + 18, SILVER_DARK)
    # Coffee mug the robot has claimed.
    canvas.rect(760, y - 52, 800, y - 2, ORANGE)
    canvas.circle(806, y - 28, 12, ORANGE)
    canvas.rect(760, y - 52, 800, y - 40, WHITE)


def draw_scene(canvas):
    """Assemble the whole meme: banners + office scene."""
    # Background wall.
    canvas.rect(0, 0, WIDTH, HEIGHT, WALL)
    # A framed "Employee of the Month" picture, now crossed out.
    canvas.rect(60, 300, 220, 420, WHITE)
    canvas.rect(70, 310, 210, 410, bytes((200, 220, 240)))
    canvas.circle(140, 350, 22, SKIN)
    canvas.rect(112, 372, 168, 402, SHIRT)
    canvas.line(72, 312, 208, 408, RED, 10)
    canvas.line(208, 312, 72, 408, RED, 10)
    # Window on the right with a sunny sky.
    canvas.rect(820, 300, 980, 470, WHITE)
    canvas.rect(832, 312, 968, 458, bytes((150, 210, 250)))
    canvas.circle(930, 350, 26, YELLOW)
    canvas.line(900, 385, 832, 385, WHITE, 6)
    # Robot at the desk, centre-left; panicking human at the right.
    draw_robot(canvas, 430, 560)
    draw_human(canvas, 880, 560)
    draw_desk(canvas, 700)
    # Top banner.
    canvas.rect(0, 0, WIDTH, 252, NAVY)
    canvas.rect(0, 252, WIDTH, 260, YELLOW)
    draw_text(canvas, "I ASKED MY AGENT", WIDTH // 2, 32, 8, YELLOW)
    draw_text(canvas, "TO ANSWER MY EMAILS", WIDTH // 2, 142, 8, WHITE)
    # Bottom banner.
    canvas.rect(0, 780, WIDTH, HEIGHT, NAVY)
    canvas.rect(0, 772, WIDTH, 780, YELLOW)
    draw_text(canvas, "IT TOLD MY BOSS", WIDTH // 2, 806, 10, YELLOW)
    draw_text(canvas, "'I QUIT.'", WIDTH // 2, 916, 10, WHITE)


# ---------------------------------------------------------------- Main

def main():
    canvas = Canvas(WIDTH, HEIGHT, WALL)
    draw_scene(canvas)
    png = encode_png(canvas.px, WIDTH, HEIGHT)
    os.makedirs(os.path.dirname(OUT_PATH), exist_ok=True)
    with open(OUT_PATH, "wb") as fh:
        fh.write(png)
    print("wrote %s (%d bytes)" % (OUT_PATH, len(png)))
    return 0


if __name__ == "__main__":
    sys.exit(main())

