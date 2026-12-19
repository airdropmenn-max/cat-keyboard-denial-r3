#!/usr/bin/env python3
"""Render entry.png for Deny Everything: The Cat on the Keyboard (R3).

Fresh visual machine: a giant charcoal cat caught sprawled over a huge
foreground keyboard. One white paw is raised to the camera in an oath of
innocence while the other paw is still smashing a glowing ENTER key; the
monitor behind shows the consequence -- an "I QUIT!!" message full of
gibberish, already sent to the boss.

Rendered locally with Pillow at 2x and downscaled to 1024x1024. The grader
never runs this file; main.py (stdlib only) copies the finished PNG.
"""
import math
import random

from PIL import Image, ImageDraw, ImageFilter, ImageFont

S = 2  # supersample factor; all coordinates below are in 1024-space
W = H = 1024
FONT = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
FONT_R = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
random.seed(20261220)


def sc(v):
    return int(round(v * S))


def box(x0, y0, x1, y1):
    return [sc(x0), sc(y0), sc(x1), sc(y1)]


def pts(seq):
    return [(sc(x), sc(y)) for x, y in seq]


def font(size, bold=True):
    return ImageFont.truetype(FONT if bold else FONT_R, sc(size))


def lerp(a, b, t):
    return tuple(int(a[i] + (b[i] - a[i]) * t) for i in range(3))


def vgrad(size, top, bottom):
    img = Image.new("RGB", (1, size))
    px = img.load()
    for y in range(size):
        px[0, y] = lerp(top, bottom, y / max(1, size - 1))
    return img.resize((size, size))


def radial_glow(center, radius, color, peak=200):
    """Soft radial glow layer (RGBA), smooth falloff, no banding steps."""
    layer = Image.new("RGBA", (W * S, H * S), (0, 0, 0, 0))
    d = ImageDraw.Draw(layer)
    cx, cy = center
    steps = 48
    for i in range(steps, 0, -1):
        r = radius * i / steps
        a = int(peak * (1 - i / steps) ** 1.6)
        d.ellipse(box(cx - r, cy - r, cx + r, cy + r), fill=color + (a,))
    return layer.filter(ImageFilter.GaussianBlur(sc(18)))


def soft_ellipse(base, bbox, color, alpha, blur=26):
    layer = Image.new("RGBA", base.size, (0, 0, 0, 0))
    d = ImageDraw.Draw(layer)
    d.ellipse(box(*bbox), fill=color + (alpha,))
    base.alpha_composite(layer.filter(ImageFilter.GaussianBlur(sc(blur))))


def soft_poly(base, seq, color, alpha, blur=16):
    layer = Image.new("RGBA", base.size, (0, 0, 0, 0))
    d = ImageDraw.Draw(layer)
    d.polygon(pts(seq), fill=color + (alpha,))
    base.alpha_composite(layer.filter(ImageFilter.GaussianBlur(sc(blur))))


def rounded(d, bbox, radius, **kw):
    d.rounded_rectangle(box(*bbox), radius=sc(radius), **kw)


def text(d, xy, s, size, fill, anchor="mm", stroke=0, stroke_fill=None, bold=True):
    d.text((sc(xy[0]), sc(xy[1])), s, font=font(size, bold), fill=fill,
           anchor=anchor, stroke_width=sc(stroke),
           stroke_fill=stroke_fill or fill)


def rotated_tile(size, draw_fn):
    tile = Image.new("RGBA", (sc(size), sc(size)), (0, 0, 0, 0))
    draw_fn(ImageDraw.Draw(tile), size)
    return tile


def paste_rot(base, tile, center, angle):
    rot = tile.rotate(angle, expand=True, resample=Image.BICUBIC)
    base.alpha_composite(rot, (sc(center[0]) - rot.width // 2,
                               sc(center[1]) - rot.height // 2))


# ---------------------------------------------------------------- palette
INK = (24, 26, 34)
CHARCOAL = (43, 47, 58)
CHARCOAL_L = (86, 94, 112)
CREAM = (247, 236, 214)
CREAM_D = (232, 211, 175)
PINK = (244, 139, 160)
PINK_D = (219, 96, 122)
AMBER = (255, 176, 64)
MINT = (126, 240, 196)
RED = (255, 84, 84)
TEAL_D = (10, 38, 52)


def background(img):
    img.paste(vgrad(W * S, (24, 72, 92), (12, 40, 58)), (0, 0))
    img.alpha_composite(radial_glow((320, 360), 450, (255, 178, 80), 190))
    img.alpha_composite(radial_glow((790, 250), 340, (90, 210, 225), 90))
    d = ImageDraw.Draw(img)
    # faint wall panels for depth, kept quiet so the cat owns the frame
    for x in range(90, 1024, 170):
        d.line([sc(x), 0, sc(x - 60), sc(700)], fill=(255, 255, 255, 14),
               width=sc(3))
    # desk surface
    d.polygon(pts([(0, 700), (1024, 640), (1024, 1024), (0, 1024)]),
              fill=(52, 36, 30, 255))
    soft_poly(img, [(0, 700), (1024, 640), (1024, 760), (0, 830)],
              (255, 180, 100), 46, blur=30)


def monitor(img):
    d = ImageDraw.Draw(img)
    # stand + neck behind the cat body
    d.polygon(pts([(730, 452), (800, 452), (820, 640), (710, 640)]),
              fill=(18, 20, 28, 255))
    rounded(d, (640, 628, 900, 664), 16, fill=(18, 20, 28, 255))
    # frame, slightly heroic size so the screen gag reads at 300px;
    # kept clear of the cat's head so every word survives the thumbnail
    rounded(d, (556, 44, 992, 452), 30, fill=(16, 18, 26, 255))
    rounded(d, (576, 64, 972, 432), 20, fill=(12, 50, 66, 255))
    # screen inner glow, top light
    soft_poly(img, [(576, 64), (972, 64), (972, 230), (576, 320)],
              (120, 220, 235), 42, blur=26)
    d = ImageDraw.Draw(img)
    # chat header: who just received the cat's resignation
    rounded(d, (596, 82, 952, 140), 16, fill=(18, 76, 96, 255))
    d.ellipse(box(612, 92, 650, 130), fill=AMBER + (255,))
    text(d, (631, 112), "B", 28, INK)
    text(d, (666, 111), "TO: BOSS", 38, CREAM, anchor="lm")
    d.ellipse(box(918, 101, 938, 121), fill=(90, 230, 140, 255))
    # the crime, huge: resignation + gibberish
    bubble = (596, 158, 952, 368)
    rounded(d, bubble, 24, fill=(250, 243, 226, 255))
    d.polygon(pts([(884, 368), (932, 368), (938, 402)]),
              fill=(250, 243, 226, 255))
    text(d, (774, 214), "I QUIT!!", 84, (214, 40, 52), stroke=2,
         stroke_fill=(150, 20, 34))
    text(d, (774, 284), "asdfghjkl;;;", 54, (12, 110, 96))
    text(d, (774, 336), "qwertyuiop!!", 42, (70, 90, 110))
    # sent pill, the irreversible part
    rounded(d, (692, 382, 952, 428), 22, fill=(214, 40, 52, 255))
    text(d, (822, 406), "SENT ✓✓ 3:04 AM", 32, (255, 255, 255))


def keycap(d, cx, cy, w, h, label, face, label_color=INK, skew=0, glow=False):
    """One chunky perspective keycap."""
    top = [(cx - w / 2 + skew, cy - h / 2), (cx + w / 2 + skew, cy - h / 2),
           (cx + w / 2, cy + h / 2), (cx - w / 2, cy + h / 2)]
    side = [(cx - w / 2, cy + h / 2), (cx + w / 2, cy + h / 2),
            (cx + w / 2, cy + h / 2 + 14), (cx - w / 2, cy + h / 2 + 14)]
    d.polygon(pts(side), fill=tuple(max(0, c - 55) for c in face) + (255,))
    d.polygon(pts(top), fill=face + (255,))
    d.line(pts(top + [top[0]]), fill=(20, 22, 30, 255), width=sc(4),
           joint="curve")
    if label:
        size = min(44, int(h * 0.52)) if len(label) == 1 else int(h * 0.4)
        text(d, (cx + skew / 2, cy + 2), label, size, label_color)
    if glow:
        d.polygon(pts(top), outline=(255, 220, 130, 255), width=sc(6))


def keyboard(img):
    d = ImageDraw.Draw(img)
    # board slab in perspective, foreground giant
    d.polygon(pts([(18, 742), (1006, 682), (1024, 1024), (0, 1024)]),
              fill=(26, 30, 44, 255))
    d.polygon(pts([(18, 742), (1006, 682), (1014, 726), (8, 792)]),
              fill=(58, 66, 88, 255))
    soft_ellipse(img, (60, 760, 980, 1010), (0, 0, 0), 90, blur=30)
    d = ImageDraw.Draw(img)
    rows = [
        (752, 58, "1234567890", 96),
        (824, 66, "QWERTYUIOP", 92),
        (902, 74, "ASDFGHJKL;", 88),
    ]
    for (cy, h, labels, x0) in rows:
        w = 84 if cy < 900 else 88
        for i, ch in enumerate(labels):
            cx = x0 + i * (w + 8) + (cy - 752) * 0.12
            face = (238, 230, 210) if (i + cy) % 3 else (196, 206, 224)
            keycap(d, cx, cy, w, h, ch, face, skew=-8)
    # (the bottom row is drawn in front of the body by foreground_keys)


def foreground_keys(img):
    """Bottom key row in FRONT of the sprawled body: unmistakable proof the
    cat is sitting on the keyboard, readable even at 300px."""
    d = ImageDraw.Draw(img)
    for i, ch in enumerate("ZXCVBN"):
        cx = 86 + i * 100
        face = (244, 236, 216) if i % 2 == 0 else (204, 214, 232)
        keycap(d, cx, 952, 92, 88, ch, face, skew=-6)
    # spacebar under the tail tip
    keycap(d, 618, 956, 150, 84, "", (244, 236, 216), skew=-6)


def enter_key(img):
    """Glowing ENTER under the guilty paw, drawn over the board."""
    img.alpha_composite(radial_glow((862, 936), 200, (255, 120, 50), 180))
    d = ImageDraw.Draw(img)
    # label sits below the paw so ENTER stays legible at thumbnail size
    keycap(d, 862, 940, 264, 118, "ENTER ↵", (255, 122, 54),
           label_color=(255, 250, 240), skew=-8, glow=True)


def tail(img):
    d = ImageDraw.Draw(img)
    # tail curls from behind the body and its tip presses the spacebar:
    # a third guilty limb, the extra gag
    path = [(690, 640), (812, 612), (884, 688), (852, 812), (742, 906),
            (624, 940)]
    for width, color in [(48, INK), (36, CHARCOAL)]:
        d.line(pts(path), fill=color + (255,), width=sc(width), joint="curve")
        for (x, y) in path:
            d.ellipse(box(x - width / 2, y - width / 2, x + width / 2,
                          y + width / 2), fill=color + (255,))
    # two soft cream bands so it reads as a tail, not a second arm
    for (x, y) in [(852, 742), (800, 856)]:
        d.ellipse(box(x - 20, y - 20, x + 20, y + 20),
                  outline=CREAM_D + (255,), width=sc(9))
    d.ellipse(box(596, 916, 656, 966), fill=CREAM + (255,),
              outline=INK + (255,), width=sc(5))


def body(img):
    # sprawled body over the middle keys, belly toward camera
    soft_ellipse(img, (80, 680, 760, 940), (0, 0, 0), 110, blur=26)
    d = ImageDraw.Draw(img)
    d.ellipse(box(88, 536, 724, 902), fill=CHARCOAL + (255,),
              outline=INK + (255,), width=sc(7))
    # smooth top-left light and bottom shade (blurred, anti-banding)
    soft_ellipse(img, (140, 540, 580, 780), CHARCOAL_L, 115, blur=52)
    soft_ellipse(img, (170, 760, 720, 910), (8, 10, 16), 100, blur=44)
    # cream belly patch, kept flat so it never reads as a glowing egg
    d.ellipse(box(262, 664, 556, 866), fill=CREAM + (255,))
    soft_ellipse(img, (292, 682, 500, 800), (255, 252, 244), 110, blur=36)
    soft_ellipse(img, (320, 790, 560, 874), CREAM_D, 110, blur=30)
    # fur strokes around the silhouette
    d = ImageDraw.Draw(img)
    for _ in range(150):
        a = random.uniform(math.pi * 0.95, math.pi * 2.05)
        cx, cy, rx, ry = 406, 719, 318, 183
        x, y = cx + rx * math.cos(a), cy + ry * math.sin(a)
        dx, dy = math.cos(a) * 16, math.sin(a) * 16
        d.line([sc(x), sc(y), sc(x + dx), sc(y + dy)],
               fill=CHARCOAL_L + (170,), width=sc(4))


def ears_and_head(img):
    d = ImageDraw.Draw(img)
    # flattened guilty ears, splayed sideways
    d.polygon(pts([(140, 286), (36, 140), (286, 156)]),
              fill=CHARCOAL + (255,), outline=INK + (255,), width=sc(7))
    d.polygon(pts([(476, 176), (612, 84), (566, 312)]),
              fill=CHARCOAL + (255,), outline=INK + (255,), width=sc(7))
    d.polygon(pts([(158, 258), (92, 176), (250, 186)]), fill=PINK_D + (255,))
    d.polygon(pts([(500, 194), (570, 138), (544, 276)]), fill=PINK_D + (255,))
    # giant head, the focal point, clear of the monitor text
    d.ellipse(box(78, 118, 584, 606), fill=CHARCOAL + (255,),
              outline=INK + (255,), width=sc(8))
    soft_ellipse(img, (112, 130, 470, 440), CHARCOAL_L, 125, blur=58)
    soft_ellipse(img, (280, 400, 588, 612), (8, 10, 16), 92, blur=48)
    # warm rim light on the left silhouette
    rim = Image.new("RGBA", img.size, (0, 0, 0, 0))
    rd = ImageDraw.Draw(rim)
    rd.arc(box(78, 118, 584, 606), start=105, end=245,
           fill=(255, 190, 100, 230), width=sc(13))
    img.alpha_composite(rim.filter(ImageFilter.GaussianBlur(sc(5))))
    d = ImageDraw.Draw(img)
    # forehead stripes
    for (x, y, ang) in [(262, 184, -14), (331, 170, 0), (400, 184, 14)]:
        d.line([sc(x - 30 * math.sin(math.radians(ang))), sc(y),
                sc(x + 30 * math.sin(math.radians(ang))), sc(y + 58)],
               fill=CHARCOAL_L + (255,), width=sc(16))
    # cheek fur tufts
    for side in (-1, 1):
        bx = 331 + side * 240
        for k in range(4):
            y = 392 + k * 42
            d.polygon(pts([(bx, y), (bx + side * 62, y + 26), (bx, y + 52)]),
                      fill=CHARCOAL + (255,), outline=INK + (255,),
                      width=sc(4))


def face(img):
    d = ImageDraw.Draw(img)
    # cream muzzle
    d.ellipse(box(186, 404, 476, 598), fill=CREAM + (255,))
    soft_ellipse(img, (220, 416, 430, 530), (255, 252, 244), 150, blur=30)
    d = ImageDraw.Draw(img)
    # huge amber eyes, pupils slid hard right toward the screen: denial
    for cx in (232, 430):
        d.ellipse(box(cx - 80, 272, cx + 80, 428), fill=(255, 250, 238, 255),
                  outline=INK + (255,), width=sc(7))
        d.ellipse(box(cx - 56, 292, cx + 56, 408), fill=AMBER + (255,))
        soft_ellipse(img, (cx - 56, 292, cx + 56, 370), (255, 214, 120),
                     170, blur=16)
        d = ImageDraw.Draw(img)
        # pupil pushed to the screen side, tiny with panic
        d.ellipse(box(cx + 16, 310, cx + 54, 390), fill=INK + (255,))
        d.ellipse(box(cx + 24, 320, cx + 44, 346), fill=(255, 255, 255, 255))
        d.ellipse(box(cx - 34, 376, cx - 16, 394), fill=(255, 255, 255, 220))
    # raised innocent brows, cream arcs high above the eyes
    for cx in (232, 430):
        d.arc(box(cx - 86, 214, cx + 86, 308), start=195, end=345,
              fill=CREAM + (255,), width=sc(16))
    # pink nose + tiny guilty "o" mouth with one fang
    d.polygon(pts([(300, 458), (362, 458), (331, 496)]),
              fill=PINK_D + (255,), outline=INK + (255,), width=sc(5))
    d.ellipse(box(298, 512, 364, 578), fill=(120, 44, 58, 255),
              outline=INK + (255,), width=sc(6))
    d.polygon(pts([(308, 518), (328, 518), (318, 550)]),
              fill=(255, 255, 255, 255))
    d.ellipse(box(312, 548, 350, 572), fill=PINK + (255,))
    # whiskers, splayed
    for side in (-1, 1):
        for k, dy in enumerate((-26, 0, 26)):
            x0 = 331 + side * 112
            x1 = 331 + side * 300
            d.line([sc(x0), sc(484 + dy), sc(x1), sc(464 + dy * 2.2)],
                   fill=(255, 250, 238, 235), width=sc(6))
    # blush of shame
    soft_ellipse(img, (112, 426, 228, 510), PINK, 110, blur=24)
    soft_ellipse(img, (436, 426, 552, 510), PINK, 110, blur=24)


def raised_paw(img):
    """The oath paw: huge white palm to camera, pink beans, left foreground."""
    d = ImageDraw.Draw(img)
    # arm from shoulder up to the palm
    d.line([sc(210), sc(720), sc(150), sc(600)], fill=INK + (255,),
           width=sc(118))
    d.line([sc(210), sc(720), sc(150), sc(600)], fill=CHARCOAL + (255,),
           width=sc(102))
    soft_ellipse(img, (60, 560, 250, 740), CHARCOAL_L, 90, blur=30)

    def draw_paw(td, size):
        c = size / 2
        td.ellipse(box(c - 104, c - 118, c + 104, c + 118),
                   fill=CREAM + (255,), outline=INK + (255,), width=sc(8))
        # toe beans
        for (x, y, r) in [(-66, -78, 27), (-23, -98, 29), (23, -98, 29),
                          (66, -78, 27)]:
            td.ellipse(box(c + x - r, c + y - r * 1.25, c + x + r,
                           c + y + r * 1.25), fill=PINK + (255,),
                       outline=PINK_D + (255,), width=sc(5))
        # main pad, heart-ish
        td.ellipse(box(c - 56, c - 18, c + 56, c + 82), fill=PINK + (255,),
                   outline=PINK_D + (255,), width=sc(5))
        td.polygon(pts([(c - 40, c + 52), (c + 40, c + 52), (c, c + 104)]),
                   fill=PINK + (255,))
        # toe separation lines
        for x in (-45, 0, 45):
            td.line([sc(c + x), sc(c - 118), sc(c + x), sc(c - 66)],
                    fill=INK + (255,), width=sc(6))

    paste_rot(img, rotated_tile(280, draw_paw), (148, 548), 12)
    # oath sparkles around the palm
    d = ImageDraw.Draw(img)
    for (x, y, r) in [(52, 400, 20), (268, 428, 15), (36, 660, 14)]:
        d.polygon(pts([(x, y - r), (x + r * 0.32, y - r * 0.32),
                       (x + r, y), (x + r * 0.32, y + r * 0.32),
                       (x, y + r), (x - r * 0.32, y + r * 0.32),
                       (x - r, y), (x - r * 0.32, y - r * 0.32)]),
                  fill=(255, 226, 140, 255), outline=INK + (255,),
                  width=sc(3))


def guilty_paw(img):
    """Right paw still planted on ENTER, starburst of impact."""
    # starburst behind paw
    cx, cy = 838, 818
    burst = []
    for i in range(24):
        a = i * math.pi / 12
        r = 168 if i % 2 == 0 else 96
        burst.append((cx + r * math.cos(a), cy + r * 0.72 * math.sin(a)))
    d = ImageDraw.Draw(img)
    d.polygon(pts(burst), fill=(255, 214, 90, 235), outline=INK + (255,),
              width=sc(5))
    # arm reaching from the body
    d.line([sc(640), sc(690), sc(806), sc(792)], fill=INK + (255,),
           width=sc(112))
    d.line([sc(640), sc(690), sc(806), sc(792)], fill=CHARCOAL + (255,),
           width=sc(96))
    # white paw squashed on the key, toes spread
    d.ellipse(box(744, 738, 932, 874), fill=CREAM + (255,),
              outline=INK + (255,), width=sc(8))
    soft_ellipse(img, (762, 748, 898, 822), (255, 252, 244), 170, blur=20)
    d = ImageDraw.Draw(img)
    for x in (792, 838, 884):
        d.line([sc(x), sc(764), sc(x - 6), sc(822)], fill=INK + (255,),
               width=sc(7))
        d.ellipse(box(x - 24, 822, x + 24, 866), fill=PINK + (255,),
                   outline=PINK_D + (255,), width=sc(4))
    # claws out, caught mid-smash
    for x in (768, 814, 860, 906):
        d.polygon(pts([(x - 10, 864), (x + 10, 864), (x, 896)]),
                  fill=(255, 255, 255, 255), outline=INK + (255,),
                  width=sc(3))


def hind_paw_and_fur(img):
    """A hind paw planted on the foreground keys (sitting proof) plus fur
    texture strokes so the charcoal body is not one flat fill."""
    d = ImageDraw.Draw(img)
    # hind paw over the Z/X keys, toes spread
    d.ellipse(box(118, 856, 330, 966), fill=CREAM + (255,),
              outline=INK + (255,), width=sc(7))
    soft_ellipse(img, (140, 866, 300, 926), (255, 252, 244), 150, blur=18)
    d = ImageDraw.Draw(img)
    for x in (172, 224, 276):
        d.line([sc(x), sc(884), sc(x - 4), sc(930)], fill=INK + (255,),
               width=sc(6))
        d.ellipse(box(x - 20, 928, x + 20, 958), fill=PINK + (255,),
                   outline=PINK_D + (255,), width=sc(4))
    # (fur texture comes from the blurred shading layers; stroke texture
    # was tried and read as scratches at thumbnail size, so it stays out)


def flying_evidence(img):
    d = ImageDraw.Draw(img)
    # three keycaps popped off, big and few (decluttered evidence)
    for (cx, cy, ch, ang, face) in [(660, 560, "!", -18, (255, 214, 90)),
                                    (742, 492, ";", 14, (196, 206, 224)),
                                    (596, 640, "?", 24, (238, 230, 210))]:
        def draw_cap(td, size, ch=ch, face=face):
            c = size / 2
            td.rounded_rectangle(box(c - 46, c - 46, c + 46, c + 46),
                                 radius=sc(16), fill=face + (255,),
                                 outline=INK + (255,), width=sc(7))
            text(td, (c, c + 2), ch, 62, INK)
        paste_rot(img, rotated_tile(150, draw_cap), (cx, cy), ang)
    d = ImageDraw.Draw(img)
    # motion arcs from the smashing paw
    for r in (196, 238):
        d.arc(box(838 - r, 818 - r * 0.72, 838 + r, 818 + r * 0.72),
              start=205, end=320, fill=(255, 255, 255, 200), width=sc(9))
    # sweat drops flying off the guilty head
    for (x, y, r, ang) in [(82, 238, 30, -30), (648, 478, 24, 30),
                           (104, 368, 22, -50)]:
        def draw_drop(td, size, r=r):
            c = size / 2
            td.polygon(pts([(c, c - r * 1.7), (c + r, c + r * 0.5),
                            (c - r, c + r * 0.5)]), fill=(120, 210, 255, 255),
                       outline=INK + (255,), width=sc(4))
            td.ellipse(box(c - r, c - r * 0.2, c + r, c + r * 1.5),
                       fill=(120, 210, 255, 255), outline=INK + (255,),
                       width=sc(4))
            td.ellipse(box(c - r * 0.45, c + r * 0.35, c - r * 0.1,
                           c + r * 0.8), fill=(255, 255, 255, 230))
        paste_rot(img, rotated_tile(130, draw_drop), (x, y), ang)


def finish(img):
    # vignette to lock focus on cat + screen
    vig = Image.new("RGBA", img.size, (0, 0, 0, 0))
    d = ImageDraw.Draw(vig)
    d.ellipse(box(-260, -200, 1284, 1224), outline=(0, 0, 0, 120),
              width=sc(260))
    img.alpha_composite(vig.filter(ImageFilter.GaussianBlur(sc(90))))
    out = img.convert("RGB").resize((W, H), Image.LANCZOS)
    out.save("entry.png", optimize=True)
    print("entry.png", out.size)


def main():
    img = Image.new("RGBA", (W * S, H * S), TEAL_D + (255,))
    background(img)
    monitor(img)
    keyboard(img)
    body(img)
    foreground_keys(img)
    enter_key(img)
    tail(img)
    ears_and_head(img)
    face(img)
    raised_paw(img)
    guilty_paw(img)
    hind_paw_and_fur(img)
    flying_evidence(img)
    finish(img)


if __name__ == "__main__":
    main()
