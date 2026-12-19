"""Szene 4: Zwei Figuren beim Smalltalk, darüber eine tickende Schachuhr."""
import math, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _kopf  # noqa: F401
from _kopf import dauer
from rot_style import *  # noqa: F401,F403
from figuren import draw_piece

DURATION = dauer("s4_smalltalk", 3.5)
CX = 340


def _uhr(d, cx, cy, links_aktiv, sec):
    d.rounded_rectangle((cx - 210, cy - 90, cx + 210, cy + 110), 26, fill=DEEP, outline=PINK, width=5)
    for k, ox in enumerate((-105, 105)):
        aktiv = (k == 0) == links_aktiv
        # Knopf oben, gedrückt wenn aktiv
        by = cy - 90 - (8 if aktiv else 26)
        d.rounded_rectangle((cx + ox - 30, by, cx + ox + 30, cy - 88), 8, fill=PINK)
        d.ellipse((cx + ox - 72, cy - 62, cx + ox + 72, cy + 82), fill=WHITE if aktiv else PINK)
        for m in range(12):
            a = m / 12 * 2 * math.pi
            d.line((cx + ox + math.sin(a) * 60, cy + 10 - math.cos(a) * 60,
                    cx + ox + math.sin(a) * 52, cy + 10 - math.cos(a) * 52), fill=DARK, width=3)
        a = (sec * 2.2 if aktiv else 0.6 + k) * 2 * math.pi / 4
        d.line((cx + ox, cy + 10, cx + ox + math.sin(a) * 48, cy + 10 - math.cos(a) * 48), fill=RED, width=6)


def _blase(img, cx, cy, text, alpha, links):
    if alpha <= 0:
        return
    lay = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(lay)
    a = int(255 * alpha)
    d.rounded_rectangle((cx - 95, cy - 45, cx + 95, cy + 45), 30, fill=WHITE + (a,))
    tx = cx - 40 if links else cx + 40
    d.polygon([(tx - 15, cy + 40), (tx + 15, cy + 40), (tx + (-25 if links else 25), cy + 80)], fill=WHITE + (a,))
    d.text((cx, cy), text, font=font(F_BOLD_IT, 46), fill=DARK + (a,), anchor="mm")
    img.alpha_composite(lay)


def render(t):
    img = background()
    d = ImageDraw.Draw(img)
    sec = t * DURATION
    links = int(sec / 0.55) % 2 == 0
    _uhr(d, CX, 420, links, sec)
    wipp = lambda k: math.sin(sec * 8 + k) * 4
    draw_piece(d, "dame", 200, 950, 280, RED, outline=PINK, width=4, kipp=wipp(0))
    draw_piece(d, "laeufer", 480, 950, 260, RED, outline=PINK, width=4, kipp=wipp(2), spiegeln=True)
    _blase(img, 200, 610, "Na?", smooth((sec - 0.5) / 0.2) * (1 - smooth((sec - 1.6) / 0.2)), True)
    _blase(img, 480, 610, "Und du?", smooth((sec - 1.2) / 0.2) * (1 - smooth((sec - 2.3) / 0.2)), False)
    glow_text(img, (CX, 200), "Selbst beim Smalltalk", font(F_IT, 62))
    s = ease_back((sec - 1.8) / 0.4)
    glow_text(img, (CX, 640), "tickt die Uhr.", font(F_BOLD, 100 * s), alpha=smooth((sec - 1.8) / 0.15))
    return img
