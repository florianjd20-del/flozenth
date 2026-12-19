"""Szene 5 (4.0 s): Koffer klappt zu, Funken steigen auf und formen "2027".
Text: "Ich nehm nur" / groß "mich" / "mit."
"""
import math
import os
import random
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from rot_style import *  # noqa: F401,F403

DURATION = 4.0

# Zielpunkte für "2027": Pixel der Ziffern abtasten
_mask = Image.new("L", (W, H), 0)
ImageDraw.Draw(_mask).text((W // 2, 300), "2027", font=font(F_BOLD, 250), fill=255, anchor="mm")
_px = _mask.load()
_rng = random.Random(27)
_targets = [(x, y) for y in range(150, 450, 9) for x in range(40, W - 40, 9) if _px[x, y] > 128]
_rng.shuffle(_targets)
_targets = _targets[:420]
_starts = [(W / 2 + _rng.uniform(-120, 120), 560 + _rng.uniform(-20, 20)) for _ in _targets]
_delay = [_rng.uniform(0.0, 0.25) for _ in _targets]
_wobble = [_rng.uniform(0, 6.28) for _ in _targets]


def _suitcase(d, cx, cy, lid):
    """Koffer von vorne; lid=0 offen (Deckel oben aufgeklappt), 1 zu."""
    w, h = 340, 210
    # Griff
    d.rounded_rectangle((cx - 60, cy - h / 2 - 50, cx + 60, cy - h / 2 + 5), 22, outline=PINK, width=12)
    # Unterteil
    d.rounded_rectangle((cx - w / 2, cy - h / 2, cx + w / 2, cy + h / 2), 26, fill=RED)
    d.rounded_rectangle((cx - w / 2, cy - h / 2, cx + w / 2, cy + h / 2), 26, outline=PINK, width=5)
    for sx in (-90, 90):  # Riemen
        d.rectangle((cx + sx - 14, cy - h / 2, cx + sx + 14, cy + h / 2), fill=DEEP)
    # Deckel: Höhe schrumpft perspektivisch, während er zuklappt
    lh = 200 * (1 - lid)
    if lh > 4:
        top = cy - h / 2 - lh
        d.rounded_rectangle((cx - w / 2 + 8, top, cx + w / 2 - 8, cy - h / 2 + 4), 20, fill=DEEP)
        d.rounded_rectangle((cx - w / 2 + 8, top, cx + w / 2 - 8, cy - h / 2 + 4), 20, outline=PINK, width=4)
    # Schloss
    d.rounded_rectangle((cx - 22, cy - h / 2 - 6, cx + 22, cy - h / 2 + 26), 6, fill=PINK)


def render(t):
    img = background()
    sec = t * DURATION
    d = ImageDraw.Draw(img)

    # Koffer: rutscht rein, klappt bei ~0.8 s zu, kleiner Hüpfer
    slide = ease_out(sec / 0.5)
    lid = smooth((sec - 0.45) / 0.35)
    bump = math.sin(clamp01((sec - 0.8) / 0.25) * math.pi) * 18
    cx, cy = W / 2, 640 + (1 - slide) * 700 - bump
    _suitcase(d, cx, cy, lid)

    # Funken: starten beim Zuklappen, fliegen zu den Ziffern
    sp = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    sd = ImageDraw.Draw(sp)
    for (tx, ty), (sx, sy), dl, wb in zip(_targets, _starts, _delay, _wobble):
        p = ease_out((sec - 0.85 - dl) / 1.1)
        if p <= 0:
            continue
        x = sx + (tx - sx) * p + math.sin(sec * 9 + wb) * 18 * (1 - p)
        y = sy + (ty - sy) * p - math.sin(p * math.pi) * 120
        r = 3.2 + 1.6 * math.sin(sec * 14 + wb)
        col = WHITE if p > 0.97 else PINK
        sd.ellipse((x - r, y - r, x + r, y + r), fill=col + (255,))
    img.alpha_composite(sp.filter(ImageFilter.GaussianBlur(7)))
    img.alpha_composite(sp)

    # Text (Safe Zone: oberhalb y=1000)
    glow_text(img, (W / 2, 790), "Ich nehm nur", font(F_IT, 74), alpha=smooth((sec - 1.6) / 0.3))
    s = ease_back((sec - 2.0) / 0.35)
    glow_text(img, (W / 2 - 60, 880), "mich", font(F_BOLD, 140 * s), alpha=smooth((sec - 2.0) / 0.15))
    glow_text(img, (W / 2 + 165, 905), "mit.", font(F_IT, 74),
              alpha=smooth((sec - 2.5) / 0.3), angle=-8 * (1 - smooth((sec - 2.5) / 0.4)))
    # Aufforderung zum Kommentieren
    glow_text(img, (W / 2, 985), "Was lässt du zurück?", font(F_IT, 50),
              fill=PINK, alpha=smooth((sec - 3.1) / 0.3), blur=8)
    return img
