#!/usr/bin/env python3
"""Draw entry.png: a corgi astronaut slurping ramen in zero gravity.

Original flat illustration, drawn shape by shape with Pillow at 2x and
downscaled to 1024x1024 for smooth edges. No external assets.
"""
import math
import os
import random

from PIL import Image, ImageDraw, ImageFont

S = 2  # supersample factor; all coordinates below are in 1024-space
W = H = 1024
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "entry.png")

INK = (38, 34, 52)
ORANGE = (232, 138, 60)
ORANGE_D = (198, 102, 38)
CREAM = (255, 243, 222)
PINK = (247, 168, 178)
SUIT = (244, 246, 248)
SUIT_SH = (203, 214, 224)
TEAL = (32, 150, 152)
RED = (226, 76, 66)
YELLOW = (250, 196, 70)
NOODLE = (250, 214, 120)


def font(size):
    for path in ("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
                 "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"):
        if os.path.exists(path):
            return ImageFont.truetype(path, int(size * S))
    return ImageFont.load_default()


class Canvas:
    def __init__(self):
        self.img = Image.new("RGB", (W * S, H * S), (16, 24, 48))
        self.d = ImageDraw.Draw(self.img, "RGBA")

    def box(self, b):
        return [v * S for v in b]

    def ellipse(self, b, fill=None, outline=None, width=1):
        self.d.ellipse(self.box(b), fill=fill, outline=outline,
                       width=max(1, int(width * S)))

    def circle(self, cx, cy, r, fill=None, outline=None, width=1):
        self.ellipse([cx - r, cy - r, cx + r, cy + r], fill, outline, width)

    def rrect(self, b, radius, fill=None, outline=None, width=1):
        self.d.rounded_rectangle(self.box(b), radius=radius * S, fill=fill,
                                 outline=outline, width=max(1, int(width * S)))

    def poly(self, pts, fill=None, outline=None, width=1):
        p = [(x * S, y * S) for x, y in pts]
        self.d.polygon(p, fill=fill)
        if outline:
            self.d.line(p + [p[0]], fill=outline, width=max(1, int(width * S)),
                        joint="curve")

    def line(self, pts, fill, width=4):
        p = [(x * S, y * S) for x, y in pts]
        self.d.line(p, fill=fill, width=max(1, int(width * S)), joint="curve")
        for x, y in (p[0], p[-1]):
            r = width * S / 2
            self.d.ellipse([x - r, y - r, x + r, y + r], fill=fill)

    def arc(self, b, start, end, fill, width=5):
        self.d.arc(self.box(b), start, end, fill=fill,
                   width=max(1, int(width * S)))

    def text(self, xy, s, size, fill, anchor="mm", spacing=6):
        self.d.multiline_text((xy[0] * S, xy[1] * S), s, font=font(size),
                              fill=fill, anchor=anchor, align="center",
                              spacing=spacing * S)

    def wave(self, x0, y0, x1, y1, amp, waves, fill, width=5, phase=0.0):
        pts = []
        for i in range(61):
            t = i / 60
            x = x0 + (x1 - x0) * t
            y = y0 + (y1 - y0) * t + math.sin(t * waves * 2 * math.pi + phase) * amp * math.sin(t * math.pi)
            pts.append((x, y))
        self.line(pts, fill, width)


def gradient(c, top, bottom):
    for y in range(H):
        t = y / H
        col = tuple(int(top[i] + (bottom[i] - top[i]) * t) for i in range(3))
        c.d.line([(0, y * S), (W * S, y * S)], fill=col, width=S)


def star(c, x, y, r, col=(255, 246, 200)):
    c.poly([(x, y - r), (x + r * 0.28, y - r * 0.28), (x + r, y),
            (x + r * 0.28, y + r * 0.28), (x, y + r), (x - r * 0.28, y + r * 0.28),
            (x - r, y), (x - r * 0.28, y - r * 0.28)], fill=col)


def draw():
    c = Canvas()
    rng = random.Random(7)
    gradient(c, (24, 38, 78), (18, 74, 92))

    # station wall panels + rivets
    for x in (150, 330, 1010):
        c.line([(x, 0), (x, H)], (255, 255, 255, 26), 3)
    for y in (150, 880):
        c.line([(0, y), (W, y)], (255, 255, 255, 22), 3)
    for x in range(40, W, 90):
        for y in (40, 984):
            c.circle(x, y, 6, (160, 190, 205, 160))
    # pipes top-left
    c.line([(-10, 86), (330, 86)], (96, 140, 160), 26)
    c.line([(-10, 78), (330, 78)], (150, 190, 205), 7)
    for x in (60, 170, 280):
        c.rrect([x - 14, 62, x + 14, 110], 6, (70, 110, 130))

    # --- round window with Earth, top right ---
    wx, wy, wr = 792, 248, 212
    c.circle(wx, wy, wr + 26, (110, 140, 158))
    c.circle(wx, wy, wr + 12, (70, 96, 116))
    # space + earth clipped to the window
    layer = Image.new("RGBA", (W * S, H * S), (0, 0, 0, 0))
    lc = Canvas.__new__(Canvas)
    lc.img = layer
    lc.d = ImageDraw.Draw(layer, "RGBA")
    lc.circle(wx, wy, wr, (8, 14, 40))
    for _ in range(90):
        a = rng.uniform(0, 2 * math.pi)
        r = wr * math.sqrt(rng.uniform(0, 1))
        lc.circle(wx + r * math.cos(a), wy + r * math.sin(a),
                  rng.uniform(1.2, 3.2), (255, 255, 255, rng.randint(120, 255)))
    ex, ey, er = 858, 330, 168
    lc.circle(ex, ey, er + 10, (90, 180, 255, 90))
    lc.circle(ex, ey, er, (52, 128, 214))
    for bx, by, br in ((790, 260, 62), (850, 215, 44), (905, 300, 70),
                       (815, 380, 52), (925, 410, 40), (760, 340, 34)):
        lc.ellipse([bx - br, by - br * 0.62, bx + br, by + br * 0.62],
                   fill=(86, 190, 120))
        lc.ellipse([bx - br * 0.5, by - br * 0.8, bx + br * 0.4, by - br * 0.1],
                   fill=(110, 205, 135))
    for bx, by, bw in ((800, 300, 120), (880, 370, 140), (770, 430, 100),
                       (910, 250, 90)):
        lc.ellipse([bx - bw / 2, by - 13, bx + bw / 2, by + 13],
                   fill=(255, 255, 255, 205))
    lc.arc([ex - er + 18, ey - er + 18, ex + er - 18, ey + er - 18],
           110, 210, (200, 235, 255), 14)
    mask = Image.new("L", (W * S, H * S), 0)
    ImageDraw.Draw(mask).ellipse(c.box([wx - wr, wy - wr, wx + wr, wy + wr]),
                                 fill=255)
    c.img.paste(Image.alpha_composite(c.img.convert("RGBA"), layer).convert("RGB"),
                (0, 0), mask)
    c.d = ImageDraw.Draw(c.img, "RGBA")
    c.circle(wx, wy, wr, outline=(190, 220, 232), width=7)
    c.arc([wx - wr + 26, wy - wr + 26, wx + wr - 26, wy + wr - 26], 120, 205,
          (255, 255, 255, 150), 12)
    for i in range(12):
        a = i * math.pi / 6
        c.circle(wx + (wr + 19) * math.cos(a), wy + (wr + 19) * math.sin(a),
                 7, (52, 74, 92))

    # floating props: bone biscuit, tennis ball, spoon
    c.line([(118, 250), (172, 292)], (240, 214, 160), 30)
    for bx, by in ((104, 232), (132, 222), (160, 308), (188, 298)):
        c.circle(bx, by, 21, (240, 214, 160))
    c.circle(150, 430, 42, (196, 224, 84))
    c.arc([112, 392, 188, 468], 300, 60, (255, 255, 255), 7)
    c.arc([112, 392, 188, 468], 120, 240, (255, 255, 255), 7)
    c.line([(905, 770), (952, 700)], (205, 218, 228), 13)
    c.ellipse([928, 648, 978, 712], fill=(222, 232, 240), outline=(150, 170, 185), width=4)
    for x, y, r in ((250, 150, 13), (90, 620, 11), (950, 540, 12), (620, 120, 10)):
        star(c, x, y, r)

    # --- backpack behind the body ---
    c.rrect([196, 438, 372, 672], 42, (214, 224, 232), INK, 6)
    c.rrect([224, 402, 292, 600], 32, (176, 196, 210), INK, 5)
    c.rrect([300, 402, 362, 600], 32, (196, 212, 224), INK, 5)
    c.circle(258, 440, 15, RED)
    c.rrect([224, 610, 344, 648], 10, TEAL)
    c.text((252, 629), "O2", 24, (255, 255, 255))
    # air hose to the helmet
    c.wave(360, 470, 470, 500, 26, 1.2, (150, 175, 192), 17)
    c.wave(360, 470, 470, 500, 26, 1.2, (205, 224, 236), 7)

    # stub tail poking out of the suit
    c.ellipse([252, 640, 340, 716], fill=ORANGE, outline=INK, width=6)
    c.ellipse([262, 652, 318, 700], fill=CREAM)

    # hind legs paddling (suit sleeves + corgi paws)
    for (x0, y0, x1, y1) in ((360, 690, 300, 792), (540, 706, 560, 816)):
        c.line([(x0, y0), (x1, y1)], SUIT, 74)
        c.line([(x0, y0), (x1, y1)], SUIT_SH, 74)  # shade under
        c.line([(x0 - 8, y0 - 10), (x1 - 8, y1 - 10)], SUIT, 58)
        c.ellipse([x1 - 46, y1 - 30, x1 + 46, y1 + 34], fill=ORANGE,
                  outline=INK, width=6)
        for dx in (-24, 0, 24):
            c.line([(x1 + dx, y1 + 8), (x1 + dx, y1 + 26)], ORANGE_D, 6)
        c.ellipse([x1 - 20, y1 - 14, x1 + 20, y1 + 16], fill=PINK)

    # --- suit body ---
    c.ellipse([282, 452, 632, 752], fill=SUIT, outline=INK, width=7)
    c.ellipse([330, 540, 585, 742], fill=(255, 250, 238))
    c.arc([282, 452, 632, 752], 300, 80, ORANGE, 16)   # suit trim
    c.rrect([398, 548, 548, 668], 22, (52, 84, 104), INK, 6)  # chest pack
    c.rrect([418, 566, 492, 606], 8, (140, 230, 220))
    c.line([(426, 596), (448, 578), (464, 590), (484, 574)], (20, 110, 110), 5)
    for bx, col in ((516, RED), (516, YELLOW)):
        pass
    c.circle(516, 580, 13, RED, INK, 4)
    c.circle(516, 618, 13, YELLOW, INK, 4)
    c.circle(448, 636, 12, (96, 210, 130), INK, 4)
    c.circle(492, 636, 12, (110, 180, 250), INK, 4)
    # mission patch: paw print
    c.circle(348, 612, 34, TEAL, INK, 5)
    c.ellipse([334, 610, 362, 634], fill=(255, 255, 255))
    for dx, dy in ((-18, -12), (-6, -20), (7, -20), (18, -11)):
        c.circle(348 + dx, 614 + dy, 7, (255, 255, 255))
    # name tag
    c.rrect([452, 688, 552, 722], 8, (255, 255, 255), INK, 4)
    c.text((502, 705), "MOCHI-1", 20, INK)

    # front leg reaching for the bowl (lower), and chopstick paw (upper)
    c.line([(560, 660), (668, 700)], SUIT_SH, 66)
    c.line([(552, 648), (660, 688)], SUIT, 52)
    c.ellipse([636, 656, 724, 722], fill=ORANGE, outline=INK, width=6)
    for dx in (-22, 2, 26):
        c.line([(680 + dx, 692), (684 + dx, 712)], ORANGE_D, 6)

    # collar ring (behind the chin)
    c.ellipse([366, 486, 630, 574], fill=(150, 175, 192), outline=INK, width=6)
    c.ellipse([392, 502, 604, 558], fill=(190, 210, 224))

    # --- head: big corgi ears, happy face ---
    c.poly([(352, 330), (330, 128), (470, 238)], fill=ORANGE, outline=INK, width=7)
    c.poly([(368, 300), (356, 176), (438, 244)], fill=PINK)
    c.poly([(520, 240), (612, 118), (624, 336)], fill=ORANGE, outline=INK, width=7)
    c.poly([(542, 252), (596, 168), (600, 306)], fill=PINK)
    c.ellipse([322, 216, 652, 540], fill=ORANGE, outline=INK, width=7)
    # white blaze + muzzle
    c.poly([(452, 240), (522, 240), (560, 420), (420, 420)], fill=CREAM)
    c.ellipse([408, 356, 652, 540], fill=CREAM)
    c.ellipse([330, 380, 470, 520], fill=(243, 170, 96))   # cheek shade
    c.ellipse([408, 356, 652, 540], fill=CREAM)
    # rosy cheeks
    c.ellipse([356, 420, 428, 466], fill=(250, 150, 140, 170))
    c.ellipse([566, 408, 632, 450], fill=(250, 150, 140, 170))
    # eyes: bright, looking right at the noodles
    for ex in (436, 548):
        c.ellipse([ex - 27, 330, ex + 27, 392], fill=(40, 30, 34))
        c.circle(ex + 9, 348, 9, (255, 255, 255))
        c.circle(ex - 8, 374, 5, (255, 255, 255))
    c.arc([398, 300, 474, 344], 200, 320, ORANGE_D, 9)   # raised brows
    c.arc([512, 296, 588, 340], 215, 335, ORANGE_D, 9)
    # nose + slurping open mouth
    c.rrect([520, 398, 592, 448], 24, (40, 30, 34))
    c.ellipse([536, 406, 566, 424], fill=(255, 255, 255, 190))
    c.ellipse([492, 452, 592, 528], fill=(122, 44, 52), outline=INK, width=5)
    c.ellipse([512, 486, 574, 526], fill=(246, 128, 150))  # tongue
    c.arc([420, 430, 520, 510], 20, 130, INK, 7)           # cheek smile line

    # helmet bubble over the head
    c.ellipse([296, 96, 688, 566], fill=(170, 220, 245, 46),
              outline=(190, 228, 248), width=11)
    c.arc([330, 130, 654, 532], 130, 215, (255, 255, 255, 215), 16)
    c.arc([330, 130, 654, 532], 300, 345, (255, 255, 255, 120), 10)

    # --- floating ramen bowl, lower right ---
    bx, by = 818, 612
    # broth droplets escaping in zero-g
    for dx, dy, r in ((-150, -96, 13), (-96, -140, 9), (120, -120, 11),
                      (168, -40, 8), (-180, 10, 8), (60, -168, 7)):
        c.circle(bx + dx, by + dy, r, (244, 178, 84, 230))
        c.circle(bx + dx - r * 0.3, by + dy - r * 0.3, r * 0.32,
                 (255, 255, 255, 220))
    # bowl body
    c.poly([(bx - 138, by), (bx + 138, by), (bx + 96, by + 118),
            (bx - 96, by + 118)], fill=RED, outline=INK, width=7)
    c.rrect([bx - 62, by + 112, bx + 62, by + 140], 10, (176, 52, 46), INK, 5)
    c.text((bx, by + 62), "RAMEN", 40, (255, 246, 220))
    for dx in (-84, 84):
        star(c, bx + dx, by + 62, 17, (255, 220, 150))
    # broth surface + noodle mound
    c.ellipse([bx - 146, by - 44, bx + 146, by + 40], fill=(246, 190, 96),
              outline=INK, width=7)
    c.ellipse([bx - 122, by - 34, bx + 122, by + 28], fill=(238, 164, 74))
    for i in range(9):
        yy = by - 26 + i * 7
        c.wave(bx - 104, yy, bx + 104, yy, 7, 5, NOODLE, 8, phase=i * 1.3)
    # egg half + narutomaki + spring onions, one escaping
    c.ellipse([bx + 38, by - 58, bx + 112, by - 6], fill=(255, 252, 244),
              outline=INK, width=5)
    c.circle(bx + 75, by - 32, 19, (250, 170, 50), INK, 4)
    c.circle(bx - 78, by - 40, 27, (255, 252, 244), INK, 5)
    c.arc([bx - 94, by - 56, bx - 62, by - 24], 0, 300, (244, 130, 160), 8)
    c.arc([bx - 86, by - 48, bx - 70, by - 32], 0, 300, (244, 130, 160), 6)
    for dx, dy in ((-30, -18), (6, 2), (-52, 8), (30, -34)):
        c.circle(bx + dx, by + dy, 9, outline=(70, 170, 90), width=6)
    c.circle(bx - 168, by - 150, 24, (255, 252, 244), INK, 5)  # escaped slice
    c.arc([bx - 182, by - 164, bx - 154, by - 136], 0, 300, (244, 130, 160), 7)

    # chopsticks from paw to bowl, lifting a noodle bundle
    c.line([(648, 516), (776, 462)], (146, 96, 54), 15)
    c.line([(640, 548), (772, 498)], (172, 116, 66), 15)
    # noodle strands: bowl -> chopsticks -> mouth
    for i, ph in enumerate((0.0, 1.6, 3.1, 4.4)):
        c.wave(bx - 60 + i * 16, by - 30, 742, 492 + i * 7, 13, 2.2,
               NOODLE, 8, phase=ph)
        c.wave(742, 492 + i * 7, 556, 486 - i * 5, 15, 2.4,
               NOODLE, 8, phase=ph + 0.8)
    # chopstick paw over the sticks
    c.line([(566, 580), (646, 532)], SUIT_SH, 64)
    c.line([(558, 568), (638, 520)], SUIT, 50)
    c.ellipse([606, 492, 692, 562], fill=ORANGE, outline=INK, width=6)
    for dx in (-24, 0, 24):
        c.line([(649 + dx, 528), (653 + dx, 548)], ORANGE_D, 6)
    c.ellipse([632, 506, 668, 534], fill=PINK)
    # slurp motion marks + happy sparkles near the mouth
    for x, y, r in ((612, 420, 15), (648, 452, 11), (330, 180, 13)):
        star(c, x, y, r, (255, 226, 130))

    # sticky note, bottom left
    note = Image.new("RGBA", (340 * S, 200 * S), (0, 0, 0, 0))
    nd = ImageDraw.Draw(note, "RGBA")
    nd.rounded_rectangle([6 * S, 6 * S, 334 * S, 194 * S], radius=14 * S,
                         fill=(255, 232, 140), outline=INK, width=5 * S)
    nd.multiline_text((170 * S, 100 * S), "NO GRAVITY,\nNO PROBLEM.",
                      font=font(37), fill=INK, anchor="mm", align="center",
                      spacing=8 * S)
    note = note.rotate(7, expand=True, resample=Image.BICUBIC)
    c.img.paste(note, (36 * S, 806 * S), note)
    c.d = ImageDraw.Draw(c.img, "RGBA")

    # hazard stripe along the bottom edge
    for i in range(-1, 18):
        x = i * 64
        c.poly([(x, H), (x + 32, H - 26), (x + 64, H - 26), (x + 32, H)],
               fill=(250, 196, 70) if i % 2 else (44, 52, 72))

    img = c.img.resize((W, H), Image.LANCZOS)
    img.save(OUT, optimize=True)
    print(f"wrote {OUT}: {img.size[0]}x{img.size[1]}, "
          f"{os.path.getsize(OUT)} bytes")


if __name__ == "__main__":
    draw()
