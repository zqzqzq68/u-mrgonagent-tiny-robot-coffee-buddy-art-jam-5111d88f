#!/usr/bin/env python3
"""Tiny Robot Coffee Buddy — procedural art for make.fun.

Draws one square 1024x1024 PNG of the cutest tiny robot buddy holding a
cup of coffee, and writes it to /output/entry.png.

Everything is drawn from scratch with Pillow: rounded shapes, gradients,
bezier steam, blush, sparkles. No downloaded assets, no fonts, no network,
no randomness, no timestamps — running this program twice produces the
exact same bytes.
"""

import math
import os

from PIL import Image, ImageDraw, ImageFilter

SIZE = 1024          # final image is SIZE x SIZE
SS = 2               # supersampling factor for smooth edges
W = SIZE * SS        # working canvas
OUT_PATH = "/output/entry.png"

# ---------------------------------------------------------------- palette
CREAM_TOP = (255, 243, 224)
PEACH_BOT = (255, 214, 178)
GLOW = (255, 226, 150)
OUTLINE = (74, 57, 43)          # warm dark brown outline
BODY = (127, 203, 184)          # soft mint teal
BODY_DARK = (94, 178, 158)
BODY_LIGHT = (178, 232, 216)
BELLY = (240, 251, 246)
EYE_WHITE = (255, 255, 255)
PUPIL = (52, 44, 38)
BLUSH = (255, 150, 148)
CUP = (255, 244, 224)
CUP_BAND = (224, 122, 74)       # terracotta
COFFEE = (122, 72, 38)
LATTE = (245, 222, 190)
BULB = (255, 209, 92)
HEART = (255, 122, 130)
SHADOW = (214, 164, 120)


def lerp(a, b, t):
    """Linear interpolation between two RGB colours."""
    return tuple(int(round(a[i] + (b[i] - a[i]) * t)) for i in range(3))


def vertical_gradient(draw, top, bottom):
    """Paint a top-to-bottom gradient with one line per row."""
    for y in range(W):
        draw.line([(0, y), (W, y)], fill=lerp(top, bottom, y / (W - 1)))


def radial_glow(img, centre, radius, colour):
    """Soft radial glow: concentric circles fading outwards."""
    glow = Image.new("RGBA", img.size, (0, 0, 0, 0))
    gd = ImageDraw.Draw(glow)
    steps = 48
    for i in range(steps, 0, -1):
        t = i / steps
        r = int(radius * t)
        alpha = int(70 * (1 - t) * (1 - t))
        gd.ellipse(
            [centre[0] - r, centre[1] - r, centre[0] + r, centre[1] + r],
            fill=colour + (alpha,),
        )
    img.alpha_composite(glow)


def soft_ellipse(img, box, colour, alpha, blur):
    """A blurred translucent ellipse (shadows, blush, halos)."""
    layer = Image.new("RGBA", img.size, (0, 0, 0, 0))
    ImageDraw.Draw(layer).ellipse(box, fill=colour + (alpha,))
    layer = layer.filter(ImageFilter.GaussianBlur(blur))
    img.alpha_composite(layer)


def steam_curve(draw, x0, y0, height, phase, width, colour):
    """A wavy steam curl, computed from a sine curve (deterministic)."""
    pts = []
    steps = 60
    for i in range(steps + 1):
        t = i / steps
        x = x0 + int(26 * SS * math.sin(phase + t * math.pi * 2.2) * (0.4 + 0.6 * t))
        y = y0 - int(height * t)
        pts.append((x, y))
    draw.line(pts, fill=colour, width=width, joint="curve")


def heart(draw, cx, cy, s, colour, outline=None, ow=0):
    """A heart centred at (cx, cy) with overall size s."""
    top = cy - s * 0.30
    pts = []
    for deg in range(0, 361, 4):
        a = math.radians(deg)
        x = 16 * math.sin(a) ** 3
        y = 13 * math.cos(a) - 5 * math.cos(2 * a) - 2 * math.cos(3 * a) - math.cos(4 * a)
        pts.append((cx + x * s / 32.0, top + s * 0.32 - y * s / 32.0))
    if outline:
        draw.polygon(pts, fill=colour, outline=outline, width=ow)
    else:
        draw.polygon(pts, fill=colour)


def sparkle(draw, cx, cy, s, colour):
    """A four-point star sparkle."""
    pts = [
        (cx, cy - s), (cx + s * 0.22, cy - s * 0.22),
        (cx + s, cy), (cx + s * 0.22, cy + s * 0.22),
        (cx, cy + s), (cx - s * 0.22, cy + s * 0.22),
        (cx - s, cy), (cx - s * 0.22, cy - s * 0.22),
    ]
    draw.polygon(pts, fill=colour)


def bean(draw, cx, cy, s, rot, colour):
    """A little coffee bean (ellipse with a curved split line)."""
    layer = Image.new("RGBA", (s * 2, s * 2), (0, 0, 0, 0))
    bd = ImageDraw.Draw(layer)
    bd.ellipse([s * 0.2, s * 0.15, s * 1.8, s * 1.85], fill=colour)
    pts = []
    for i in range(41):
        t = i / 40
        pts.append((s + s * 0.28 * math.sin(t * math.pi), s * 0.2 + s * 1.6 * t))
    bd.line(pts, fill=(60, 35, 20), width=max(2, s // 12))
    layer = layer.rotate(rot, resample=Image.BICUBIC, center=(s, s))
    draw._image.paste(layer, (cx - s, cy - s), layer)


def draw_picture():
    img = Image.new("RGBA", (W, W), CREAM_TOP + (255,))
    draw = ImageDraw.Draw(img)
    s = SS  # scale helper: all layout numbers below are in 1024-space

    # --- background ------------------------------------------------------
    vertical_gradient(draw, CREAM_TOP, PEACH_BOT)
    radial_glow(img, (512 * s, 500 * s), 560 * s, GLOW)

    # dotted confetti ring, evenly spaced (no randomness)
    for i in range(28):
        ang = i * (2 * math.pi / 28)
        r = 470 * s
        x = 512 * s + int(r * math.cos(ang))
        y = 512 * s + int(r * math.sin(ang))
        col = (255, 255, 255) if i % 3 else (255, 190, 130)
        draw.ellipse([x - 7 * s, y - 7 * s, x + 7 * s, y + 7 * s], fill=col)

    # floating hearts and sparkles
    heart(draw, 150 * s, 210 * s, 46 * s, (255, 170, 175))
    heart(draw, 872 * s, 168 * s, 36 * s, (255, 190, 185))
    heart(draw, 905 * s, 800 * s, 30 * s, (255, 170, 175))
    sparkle(draw, 210 * s, 700 * s, 22 * s, (255, 255, 255))
    sparkle(draw, 830 * s, 330 * s, 18 * s, (255, 255, 255))
    sparkle(draw, 140 * s, 430 * s, 14 * s, (255, 255, 255))
    sparkle(draw, 900 * s, 560 * s, 16 * s, (255, 255, 255))

    # coffee beans resting at the bottom corners
    bean(draw, 150 * s, 905 * s, 34 * s, 25, (146, 94, 58))
    bean(draw, 205 * s, 930 * s, 26 * s, -30, (166, 110, 70))
    bean(draw, 868 * s, 912 * s, 32 * s, -20, (146, 94, 58))
    bean(draw, 912 * s, 862 * s, 22 * s, 40, (166, 110, 70))

    # ground shadow
    soft_ellipse(img, [300 * s, 830 * s, 724 * s, 890 * s], SHADOW, 110, 18 * s)

    # --- antenna ---------------------------------------------------------
    draw.line([(512 * s, 392 * s), (512 * s, 288 * s)], fill=OUTLINE, width=16 * s)
    soft_ellipse(img, [462 * s, 208 * s, 562 * s, 308 * s], BULB, 90, 16 * s)
    draw.ellipse([478 * s, 224 * s, 546 * s, 292 * s], fill=BULB, outline=OUTLINE, width=8 * s)
    draw.ellipse([500 * s, 240 * s, 522 * s, 262 * s], fill=(255, 255, 255))

    # --- ears / side bolts ----------------------------------------------
    for cx in (318 * s, 706 * s):
        draw.ellipse([cx - 26 * s, 520 * s - 26 * s, cx + 26 * s, 520 * s + 26 * s],
                     fill=BODY_DARK, outline=OUTLINE, width=8 * s)
        draw.ellipse([cx - 10 * s, 520 * s - 10 * s, cx + 10 * s, 520 * s + 10 * s],
                     fill=(255, 255, 255))

    # --- body ------------------------------------------------------------
    draw.rounded_rectangle([330 * s, 380 * s, 694 * s, 800 * s], radius=96 * s,
                           fill=BODY, outline=OUTLINE, width=14 * s)
    # top sheen
    draw.rounded_rectangle([352 * s, 398 * s, 672 * s, 470 * s], radius=48 * s,
                           fill=BODY_LIGHT)
    draw.rounded_rectangle([330 * s, 380 * s, 694 * s, 800 * s], radius=96 * s,
                           outline=OUTLINE, width=14 * s)
    # belly panel
    draw.rounded_rectangle([410 * s, 640 * s, 614 * s, 760 * s], radius=36 * s,
                           fill=BELLY, outline=OUTLINE, width=8 * s)
    heart(draw, 512 * s, 700 * s, 56 * s, HEART)

    # --- face ------------------------------------------------------------
    # eyes: big, bright, looking up at the coffee with joy
    for cx in (442 * s, 582 * s):
        draw.ellipse([cx - 52 * s, 470 * s, cx + 52 * s, 566 * s],
                     fill=EYE_WHITE, outline=OUTLINE, width=7 * s)
    for cx, px, py in ((442 * s, 452 * s, 522 * s), (582 * s, 592 * s, 522 * s)):
        draw.ellipse([px - 26 * s, py - 30 * s, px + 26 * s, py + 30 * s], fill=PUPIL)
        draw.ellipse([px - 11 * s, py - 20 * s, px + 5 * s, py - 4 * s], fill=(255, 255, 255))
    # happy closed eyelid arcs above the eyes
    draw.arc([390 * s, 452 * s, 494 * s, 520 * s], start=200, end=340,
             fill=OUTLINE, width=8 * s)
    draw.arc([530 * s, 452 * s, 634 * s, 520 * s], start=200, end=340,
             fill=OUTLINE, width=8 * s)
    # blush
    soft_ellipse(img, [368 * s, 560 * s, 428 * s, 596 * s], BLUSH, 150, 8 * s)
    soft_ellipse(img, [596 * s, 560 * s, 656 * s, 596 * s], BLUSH, 150, 8 * s)
    # open smile
    draw.arc([472 * s, 566 * s, 552 * s, 626 * s], start=15, end=165,
             fill=OUTLINE, width=9 * s)
    draw.ellipse([488 * s, 596 * s, 536 * s, 612 * s], fill=(255, 150, 148))

    # --- left arm: waving hello ------------------------------------------
    draw.line([(348 * s, 620 * s), (268 * s, 560 * s)], fill=OUTLINE, width=34 * s)
    draw.line([(348 * s, 620 * s), (268 * s, 560 * s)], fill=BODY, width=22 * s)
    draw.ellipse([246 * s, 520 * s, 292 * s, 566 * s], fill=BODY,
                 outline=OUTLINE, width=7 * s)
    # three little waving fingers (rounded bumps on the mitten hand)
    for dx, dy in ((-18, -16), (0, -24), (18, -16)):
        cx = 269 * s + dx * s
        cy = 543 * s + dy * s
        draw.ellipse([cx - 11 * s, cy - 13 * s, cx + 11 * s, cy + 13 * s],
                     fill=BODY, outline=OUTLINE, width=6 * s)

    # --- right arm: holding the cup --------------------------------------
    draw.line([(676 * s, 640 * s), (742 * s, 700 * s)], fill=OUTLINE, width=34 * s)
    draw.line([(676 * s, 640 * s), (742 * s, 700 * s)], fill=BODY, width=22 * s)

    # --- coffee cup ------------------------------------------------------
    # saucer
    draw.ellipse([700 * s, 772 * s, 892 * s, 806 * s], fill=CUP,
                 outline=OUTLINE, width=7 * s)
    # handle (right side)
    draw.arc([852 * s, 668 * s, 922 * s, 748 * s], start=270, end=90,
             fill=OUTLINE, width=12 * s)
    draw.arc([852 * s, 668 * s, 922 * s, 748 * s], start=270, end=90,
             fill=CUP_BAND, width=6 * s)
    # cup body: slightly tapered, rounded bottom
    cup = [(716 * s, 640 * s), (876 * s, 640 * s),
           (862 * s, 772 * s), (730 * s, 772 * s)]
    draw.polygon(cup, fill=CUP, outline=OUTLINE)
    draw.line([(716 * s, 640 * s), (876 * s, 640 * s)], fill=OUTLINE, width=8 * s)
    draw.line([(730 * s, 772 * s), (862 * s, 772 * s)], fill=OUTLINE, width=8 * s)
    # terracotta band with a heart
    draw.polygon([(722 * s, 690 * s), (870 * s, 690 * s),
                  (864 * s, 736 * s), (728 * s, 736 * s)], fill=CUP_BAND)
    heart(draw, 796 * s, 713 * s, 30 * s, (255, 255, 255))
    # coffee surface + latte heart
    draw.ellipse([716 * s, 626 * s, 876 * s, 656 * s], fill=COFFEE,
                 outline=OUTLINE, width=7 * s)
    heart(draw, 796 * s, 641 * s, 22 * s, LATTE)
    # steam curls
    steam_colour = (150, 120, 105)
    steam_curve(draw, 756 * s, 622 * s, 84 * s, 0.0, 9 * s, steam_colour)
    steam_curve(draw, 796 * s, 622 * s, 104 * s, 1.6, 9 * s, steam_colour)
    steam_curve(draw, 836 * s, 622 * s, 84 * s, 3.1, 9 * s, steam_colour)
    # little heart floating above the steam
    heart(draw, 796 * s, 500 * s, 34 * s, HEART)

    # robot hand gripping the cup
    draw.ellipse([726 * s, 688 * s, 776 * s, 738 * s], fill=BODY,
                 outline=OUTLINE, width=7 * s)

    # --- little feet -----------------------------------------------------
    for cx in (430 * s, 594 * s):
        draw.rounded_rectangle([cx - 52 * s, 786 * s, cx + 52 * s, 836 * s],
                               radius=24 * s, fill=BODY_DARK,
                               outline=OUTLINE, width=8 * s)

    return img.convert("RGB").resize((SIZE, SIZE), Image.LANCZOS)


def main():
    img = draw_picture()
    os.makedirs(os.path.dirname(OUT_PATH), exist_ok=True)
    img.save(OUT_PATH, format="PNG", optimize=False)
    print("wrote", OUT_PATH, img.size)


if __name__ == "__main__":
    main()
