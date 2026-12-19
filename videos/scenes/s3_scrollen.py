"""Szene 3: "Nur noch eins." – Scrollen um 03:12.

Handy-Umriss, darin rasen Feed-Balken nach oben, Uhr "03:12",
Akku leert sich, dann geht der Bildschirm aus (dunkel, kleines Glühen).
Safe Zone: alles in x < 620, y 150..1000.
"""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from rot_style import *  # noqa: F401,F403
import math
import random
from PIL import Image, ImageDraw, ImageFilter

DURATION = 3.0

CX = 340                    # Bildmitte der Safe Zone
PW, PH = 300, 560           # Handy außen
PX, PY = CX, 585            # Handy-Mittelpunkt
BEZEL = 15
SW, SH = PW - 2 * BEZEL, PH - 2 * BEZEL

F_TOP = font(F_BOLD_IT, 88)
F_CLOCK = font(F_BOLD, 28)
TOP = "Nur noch"
BIG = "eins."


def _make_feed():
    """Langer Streifen mit Feed-Karten (deterministisch)."""
    rng = random.Random(33)
    strip_h = 4200
    strip = Image.new("RGBA", (SW, strip_h), DEEP + (255,))
    d = ImageDraw.Draw(strip)
    y = 10
    while y < strip_h - 10:
        kind = rng.random()
        if kind < 0.45:      # Post mit Bild
            h = rng.randint(180, 240)
            d.rounded_rectangle((12, y, SW - 12, y + h), 18, fill=RED)
            d.ellipse((24, y + 12, 58, y + 46), fill=PINK)
            d.rounded_rectangle((70, y + 18, 70 + rng.randint(70, 130), y + 30), 6, fill=PINK)
            d.rounded_rectangle((24, y + 58, SW - 24, y + h - 38), 12, fill=MID)
            d.ellipse((24, y + h - 30, 42, y + h - 12), fill=PINK)
            d.ellipse((54, y + h - 30, 72, y + h - 12), outline=PINK, width=3)
        elif kind < 0.8:     # Text-Post
            h = rng.randint(100, 125)
            d.rounded_rectangle((12, y, SW - 12, y + h), 18, fill=RED)
            d.ellipse((24, y + 12, 58, y + 46), fill=PINK)
            d.rounded_rectangle((70, y + 18, 70 + rng.randint(80, 150), y + 30), 6, fill=PINK)
            for k in range(2):
                ww = rng.randint(120, SW - 64)
                d.rounded_rectangle((24, y + 60 + k * 22, 24 + ww, y + 70 + k * 22), 5, fill=WHITE)
        else:                # Reel-Kacheln
            h = 110
            cw = (SW - 24 - 2 * 10) // 3
            for k in range(3):
                x0 = 12 + k * (cw + 10)
                d.rounded_rectangle((x0, y, x0 + cw, y + h), 14, fill=MID if k % 2 else RED)
                d.polygon([(x0 + cw // 2 - 9, y + h // 2 - 13), (x0 + cw // 2 - 9, y + h // 2 + 13),
                           (x0 + cw // 2 + 13, y + h // 2)], fill=PINK)
        y += h + 14
    return strip


_FEED = _make_feed()
_MASK = Image.new("L", (SW, SH), 0)
ImageDraw.Draw(_MASK).rounded_rectangle((0, 0, SW - 1, SH - 1), 32, fill=255)


def _scroll_offset(t):
    tt = clamp01((t - 0.05) / 0.69)
    return 2700 * (0.3 * tt + 0.7 * tt ** 2)   # wird immer schneller


def _screen(t):
    off = int(_scroll_offset(t)) % (_FEED.height - SH)
    scr = _FEED.crop((0, off, SW, off + SH))
    speed = clamp01((t - 0.15) / 0.5)
    if speed > 0.05:   # vertikale Bewegungsunschärfe
        k = 1 + int(speed * 9)
        scr = scr.resize((SW, max(8, SH // k)), Image.BILINEAR).resize((SW, SH), Image.BILINEAR)
    d = ImageDraw.Draw(scr)
    d.rectangle((0, 0, SW, 54), fill=DARK)
    d.text((24, 30), "03:12", font=F_CLOCK, fill=WHITE, anchor="lm")
    lvl = 1 - smooth((t - 0.08) / 0.62)
    bx, by = SW - 78, 18
    d.rounded_rectangle((bx, by, bx + 48, by + 24), 5, outline=PINK, width=3)
    d.rectangle((bx + 49, by + 7, bx + 54, by + 17), fill=PINK)
    low = lvl < 0.25
    blink = low and int(t * 40) % 2 == 0
    if lvl > 0.02 and not blink:
        d.rectangle((bx + 5, by + 5, bx + 5 + int(38 * lvl), by + 19), fill=RED if low else PINK)
    return scr


def _phone(t):
    ph = Image.new("RGBA", (PW, PH), (0, 0, 0, 0))
    d = ImageDraw.Draw(ph)
    d.rounded_rectangle((0, 0, PW - 1, PH - 1), 46, fill=DARK, outline=PINK, width=6)
    off = smooth((t - 0.74) / 0.08)          # 0 = an, 1 = aus
    layer = Image.new("RGBA", (SW, SH), DARK + (255,))
    if off < 1:
        scr = _screen(t)
        hh = max(2, int(SH * (1 - off) ** 2))  # Röhren-Aus: staucht auf eine Linie
        scr = scr.resize((SW, hh), Image.BILINEAR)
        if off > 0:
            scr = Image.blend(scr, Image.new("RGBA", scr.size, WHITE + (255,)), min(1, off * 1.5))
        layer.paste(scr, (0, (SH - hh) // 2))
    ph.paste(layer, (BEZEL, BEZEL), _MASK)
    d.rounded_rectangle((PW // 2 - 36, BEZEL + 8, PW // 2 + 36, BEZEL + 28), 10, fill=DARK)
    return ph


def _glow_layer(img, layer, glow=RED, blur=14):
    a = layer.split()[3]
    g = Image.merge("RGBA", [Image.new("L", (W, H), c) for c in glow] + [a])
    img.alpha_composite(g.filter(ImageFilter.GaussianBlur(blur)))
    img.alpha_composite(layer)


def _top_layer(t):
    """'Nur noch' – Buchstaben fallen einzeln von oben rein und wippen mit."""
    layer = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(layer)
    x = CX - d.textlength(TOP, font=F_TOP) / 2
    for i, ch in enumerate(TOP):
        cw = d.textlength(ch, font=F_TOP)
        k = clamp01((t - 0.01 - i * 0.015) / 0.09)
        if k > 0:
            e = ease_back(k)
            wob = 5 * math.sin(t * 26 + i * 0.8) * smooth((t - 0.3) / 0.2) * (1 - smooth((t - 0.72) / 0.06))
            d.text((x + cw / 2, 250 - (1 - e) * 120 + wob), ch, font=F_TOP,
                   fill=WHITE + (int(255 * min(1, k * 2)),), anchor="ms")
        x += cw
    return layer


def render(t):
    img = background()

    # Handy: Pop-in mit Drehung, Zittern wenn der Akku leer wird
    k = clamp01(t / 0.14)
    s = 0.4 + 0.6 * ease_back(k)
    ang = (1 - ease_out(k)) * -14
    shake = 5 * math.sin(t * 300) if 0.6 < t < 0.74 else 0
    ph = _phone(t).resize((max(2, int(PW * s)), max(2, int(PH * s))), Image.BICUBIC)
    if ang:
        ph = ph.rotate(ang, resample=Image.BICUBIC, expand=True)
    layer = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    layer.alpha_composite(ph, (int(PX + shake - ph.width / 2), int(PY - ph.height / 2)))
    on = 1 - smooth((t - 0.74) / 0.08)
    a = layer.split()[3].point(lambda v: int(v * (0.35 + 0.65 * on)))
    g = Image.merge("RGBA", [Image.new("L", (W, H), c) for c in RED] + [a])
    img.alpha_composite(g.filter(ImageFilter.GaussianBlur(26)))
    img.alpha_composite(layer)

    # Bildschirm aus: kleines Glühen, das langsam verlischt
    if t > 0.78:
        f = smooth((t - 0.78) / 0.06) * (1 - 0.55 * smooth((t - 0.86) / 0.14))
        r = 4 + 12 * (1 - smooth((t - 0.8) / 0.2))
        dot = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        ImageDraw.Draw(dot).ellipse((PX - r * 3, PY - r, PX + r * 3, PY + r), fill=PINK + (int(255 * f),))
        img.alpha_composite(dot.filter(ImageFilter.GaussianBlur(22)))
        img.alpha_composite(dot.filter(ImageFilter.GaussianBlur(4)))

    _glow_layer(img, _top_layer(t))

    # "eins." poppt mit Drehung, pulsiert bei jedem "noch eins"-Ruck
    k = clamp01((t - 0.2) / 0.12)
    if k > 0:
        e = ease_back(k)
        pulse = 0.06 * max(0.0, math.sin(t * 34)) * smooth((t - 0.35) / 0.1) * (1 - smooth((t - 0.72) / 0.05))
        glow_text(img, (CX, 935 - (1 - e) * 50), BIG, font(F_BOLD_IT, max(4, 120 * (e + pulse))),
                  angle=(1 - e) * 25 - 4, alpha=min(1, k * 2), blur=16)

    return vignette(img, 0.5)
