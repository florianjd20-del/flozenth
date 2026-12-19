"""Szene 5: Ein König allein auf dem Brett, kippt um. Nur ich / spiel nicht mit. / Schach. Matt."""
import math, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _kopf  # noqa: F401
from _kopf import dauer
from rot_style import *  # noqa: F401,F403
from figuren import brett, draw_piece

DURATION = dauer("s5_koenig", 4.5)
CX = 340
FELD = 85
X0, Y0 = CX - 3 * FELD, 560   # 6x4 Brett


def render(t):
    img = background()
    d = ImageDraw.Draw(img)
    sec = t * DURATION
    fall = DURATION - 2.1   # Zeitpunkt des Umfallens
    brett(d, X0, Y0, 6, 4, FELD, DEEP, DARK)
    # Andere Figuren gleiten vom Brett weg (er bleibt allein)
    weg = smooth(sec / 1.0)
    for k, (art, fx, fy) in enumerate((("turm", 0, 1), ("springer", 5, 0), ("bauer", 1, 3),
                                       ("laeufer", 4, 3), ("dame", 5, 2))):
        x = X0 + FELD * fx + FELD / 2 + (-1 if fx < 3 else 1) * weg * 420
        y = Y0 + FELD * (fy + 1) - 8
        draw_piece(d, art, x, y, 110, (170, 20, 38), outline=PINK, width=3)
    # König: wackelt, kippt bei ~2.6 s um, prallt leicht nach
    kx, ky = CX, Y0 + FELD * 3 - 8
    p = clamp01((sec - fall) / 0.45)
    kipp = 84 * p * p + (math.sin(clamp01((sec - fall - 0.45) / 0.35) * math.pi) * -8 if sec > fall + 0.45 else 0)
    wackel = math.sin(sec * 9) * 3 * (1 - p) * smooth((sec - 1.5) / 0.5)
    glow_shape(img, lambda dd: draw_piece(dd, "koenig", kx, ky, 240, WHITE, kipp=kipp + wackel), blur=14)
    # Text
    glow_text(img, (CX, 210), "Nur ich", font(F_BOLD_IT, 96), alpha=smooth((sec - 0.4) / 0.25))
    glow_text(img, (CX, 300), "spiel nicht mit.", font(F_IT, 70), alpha=smooth((sec - 1.0) / 0.3))
    s1 = ease_back((sec - fall - 0.1) / 0.35)
    s2 = ease_back((sec - fall - 0.6) / 0.35)
    glow_text(img, (CX - 105, 930), "Schach.", font(F_BOLD, 84 * s1), alpha=smooth((sec - fall - 0.1) / 0.15))
    glow_text(img, (CX + 175, 930), "Matt.", font(F_BOLD, 84 * s2), alpha=smooth((sec - fall - 0.6) / 0.15))
    return img
