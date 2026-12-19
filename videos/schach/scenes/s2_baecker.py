"""Szene 2: Bäckerei-Theke, eine Hand schiebt einen Brötchen-Bauern ein Feld vor."""
import math, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _kopf  # noqa: F401
from _kopf import dauer
from rot_style import *  # noqa: F401,F403
from figuren import brett, draw_piece

DURATION = dauer("s2_baecker", 4.0)
CX = 340
FELD = 130
BX, BY = CX - 2 * FELD, 600   # Brett auf der Theke (4 Felder breit)


def render(t):
    img = background()
    d = ImageDraw.Draw(img)
    sec = t * DURATION
    # Markise mit Streifen
    for i in range(8):
        c = RED if i % 2 == 0 else PINK
        d.rectangle((40 + i * 75, 450, 40 + (i + 1) * 75, 490), fill=c)
        d.pieslice((40 + i * 75, 470, 40 + (i + 1) * 75, 520), 0, 180, fill=c)
    # Theke
    d.rounded_rectangle((60, BY + FELD, 620, 960), 18, fill=DEEP, outline=PINK, width=4)
    # Auslage: Brote und Brezeln in der Theke
    for k in range(4):
        bx = 135 + k * 140
        d.ellipse((bx - 55, 800, bx + 55, 870), fill=PINK)
        for j in (-1, 0, 1):
            d.line((bx + j * 25 - 10, 815, bx + j * 25 + 10, 855), fill=RED, width=5)
    d.text((340, 915), "BÄCKEREI", font=font(F_BOLD, 40), fill=PINK, anchor="mm")
    brett(d, BX, BY, 4, 1, FELD, PINK, (230, 150, 160))
    # Brötchen-Bauern: bewegter Bauer rutscht ein Feld nach rechts
    for i in (0, 3):
        draw_piece(d, "bauer", BX + FELD * i + FELD / 2, BY + FELD - 8, 110, RED, outline=DARK, width=3)
    move = ease_out((sec - 1.2) / 0.6)
    px = BX + FELD * 1.5 + FELD * move
    hop = math.sin(clamp01((sec - 1.2) / 0.6) * math.pi) * 30
    draw_piece(d, "bauer", px, BY + FELD - 8 - hop, 140, WHITE, outline=DARK, width=3)
    for k in range(3):  # Brötchen-Einschnitte
        y = BY + FELD - 8 - hop - 140 * 0.70 + (k - 1) * 12
        d.line((px - 12, y - 4, px + 12, y + 4), fill=RED, width=4)
    # Hand/Arm von links
    reach = ease_out(sec / 0.7) * (1 - smooth((sec - 2.2) / 0.6))
    hx = px - 75 - (1 - reach) * 380
    if hx > 0:
        d.rounded_rectangle((-40, BY - 10, hx, BY + 30), 20, fill=PINK)          # Ärmel/Arm
        d.rounded_rectangle((hx - 10, BY - 30, hx + 35, BY + 45), 18, fill=WHITE)  # Hand
    # Text
    glow_text(img, (CX, 170), "Der Bäcker", font(F_IT, 74))
    glow_text(img, (CX, 235), "jeden Morgen", font(F_IT, 54), fill=PINK, alpha=smooth((sec - 0.5) / 0.3), blur=8)
    s = ease_back((sec - 1.6) / 0.4)
    glow_text(img, (CX, 318), "einen Bauern", font(F_BOLD, 92 * s), alpha=smooth((sec - 1.6) / 0.15))
    s2 = ease_back((sec - 2.0) / 0.35)
    glow_text(img, (CX + 185, 393), "vor.", font(F_BOLD_IT, 80 * s2), alpha=smooth((sec - 2.0) / 0.15))
    return img
