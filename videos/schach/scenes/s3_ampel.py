"""Szene 3: Ampel, Zebrastreifen als Schachbrett, Springer hüpfen im L."""
import math, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _kopf  # noqa: F401
from _kopf import dauer
from rot_style import *  # noqa: F401,F403
from figuren import brett, draw_piece

DURATION = dauer("s3_ampel", 3.5)
CX = 340
FELD = 90
X0, Y0 = 70, 640   # Brett 6x4 Felder


def _l_weg(p, sx, sy, rechts):
    """L-Sprung: 2 Felder hoch, 1 zur Seite. p 0..1 -> (x, y, hoehe-ueber-boden)"""
    if p < 0.66:
        q = p / 0.66
        return sx, sy - 2 * FELD * ease_out(q), math.sin(q * math.pi) * 60
    q = (p - 0.66) / 0.34
    return sx + (FELD if rechts else -FELD) * ease_out(q), sy - 2 * FELD, math.sin(q * math.pi) * 40


def render(t):
    img = background()
    d = ImageDraw.Draw(img)
    sec = t * DURATION
    brett(d, X0, Y0, 6, 4, FELD, PINK, DEEP)
    # Ampel rechts
    d.rectangle((585, 330, 600, Y0), fill=PINK)
    d.rounded_rectangle((548, 420, 638, 600), 16, fill=DARK, outline=PINK, width=4)
    gruen = sec > 0.6
    d.ellipse((568, 438, 618, 488), fill=RED if not gruen else DEEP)
    d.ellipse((568, 530, 618, 580), fill=PINK if gruen else DEEP)
    if gruen:
        draw_piece(d, "springer", 593, 572, 36, RED)
    # Springer starten nacheinander
    for k, (col, rechts) in enumerate(((0, True), (2, False), (4, True))):
        sx, sy = X0 + FELD * col + FELD / 2, Y0 + FELD * 4 - 10
        p = clamp01((sec - 0.8 - k * 0.35) / 0.9)
        x, y, h = _l_weg(p, sx, sy, rechts)
        # Spur des L
        if p > 0:
            d.line((sx, sy - 30, sx, y - 30), fill=RED, width=6)
            if p > 0.66:
                d.line((sx, sy - 2 * FELD - 30, x, sy - 2 * FELD - 30), fill=RED, width=6)
        draw_piece(d, "springer", x, y - h, 120, WHITE if k == 1 else (235, 200, 205),
                   outline=DARK, width=3, spiegeln=not rechts)
    glow_text(img, (CX, 200), "An der Ampel", font(F_IT, 74))
    s = ease_back((sec - 1.4) / 0.4)
    glow_text(img, (CX - 40, 340), "im L.", font(F_BOLD, 170 * s), alpha=smooth((sec - 1.4) / 0.15),
              angle=-10 * (1 - smooth((sec - 1.4) / 0.5)))
    return img
