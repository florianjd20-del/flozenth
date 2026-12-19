"""Szene 1: Skyline aus Schachfiguren wächst hoch. Text: In dieser Stadt / spielen alle / Schach."""
import math, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _kopf  # noqa: F401
from _kopf import dauer
from rot_style import *  # noqa: F401,F403
from figuren import brett, draw_piece

DURATION = dauer("s1_stadt", 3.5)
CX, BODEN = 340, 880
# (art, x, höhe, verzögerung)
HAEUSER = [("turm", 95, 290, 0.00), ("laeufer", 205, 360, 0.06), ("koenig", 330, 430, 0.12),
           ("dame", 455, 380, 0.18), ("turm", 570, 310, 0.24), ("bauer", 645, 200, 0.30)]


def render(t):
    img = background()
    d = ImageDraw.Draw(img)
    sec = t * DURATION
    # Boden: Schachbrett-Streifen
    brett(d, -20, BODEN, 12, 2, 62, DEEP, DARK, versatz=int(sec * 4) % 2)
    # Häuser wachsen von unten (Pop)
    for k, (art, x, h, dl) in enumerate(HAEUSER):
        s = ease_back((sec - dl) / 0.45)
        if s <= 0:
            continue
        hh = h * s
        col = RED if k % 2 else (190, 18, 38)
        draw_piece(d, art, x, BODEN, hh, col, outline=PINK, width=4)
        # Fenster in Türmen und König
        if art in ("turm", "koenig") and s > 0.9:
            for r in range(3):
                for c in (-1, 1):
                    on = (int(sec * 3) + r + c + k) % 3 != 0
                    wx, wy = x + c * hh * 0.06, BODEN - hh * (0.25 + r * 0.15)
                    d.rectangle((wx - 9, wy - 12, wx + 9, wy + 12), fill=PINK if on else DEEP)
    # Text
    glow_text(img, (CX, 180), "In dieser Stadt", font(F_IT, 70), alpha=1.0)
    glow_text(img, (CX, 255), "spielen alle", font(F_IT, 70), alpha=smooth((sec - 0.9) / 0.3))
    s = ease_back((sec - 1.5) / 0.4)
    glow_text(img, (CX, 355), "Schach.", font(F_BOLD, 130 * s), alpha=smooth((sec - 1.5) / 0.15),
              angle=6 * math.sin(sec * 3) * (1 - smooth((sec - 2.2) / 0.5)))
    return img
