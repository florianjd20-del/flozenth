"""Szene 4: Jahresstatistik-Karte "Minuten gezweifelt".

Zähler rast (mit Beschleunigen/Abbremsen) bis 525.600, wird rot durchgestrichen,
darunter springt eine "0" hoch. Klein oben: "Dein 2026 Rückblick".
Safe Zone: alles in x < 620, y 150..1000.
"""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from rot_style import *  # noqa: F401,F403
import math
import random
from PIL import Image, ImageDraw, ImageFilter

DURATION = 3.0

CX = 340
CARD = (70, 270, 610, 965)
CCY = (CARD[1] + CARD[3]) / 2
TARGET = 525600


def de_num(n):
    return f"{n:,}".replace(",", ".")


def _card_base():
    """Karte mit flachen Deko-Formen (ohne Text), einmal vorberechnet."""
    w, h = CARD[2] - CARD[0], CARD[3] - CARD[1]
    c = Image.new("RGBA", (w, h), DEEP + (255,))
    d = ImageDraw.Draw(c)
    # große Kreise / Bögen in den Ecken
    d.ellipse((w - 230, -150, w + 130, 210), fill=RED)
    d.ellipse((w - 150, -70, w + 50, 130), fill=MID)
    d.ellipse((-160, h - 170, 120, h + 110), fill=MID)
    d.ellipse((-90, h - 100, 50, h + 40), fill=RED)
    # Wellenband
    pts = [(x, 300 + 16 * math.sin(x / 38)) for x in range(0, w + 1, 6)]
    d.line(pts, fill=MID, width=10)
    mask = Image.new("L", (w, h), 0)
    ImageDraw.Draw(mask).rounded_rectangle((0, 0, w - 1, h - 1), 40, fill=255)
    out = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    out.paste(c, (0, 0), mask)
    ImageDraw.Draw(out).rounded_rectangle((0, 0, w - 1, h - 1), 40, outline=PINK, width=5)
    return out


_CARD = _card_base()

rng = random.Random(44)
_CONF = [(rng.uniform(-math.pi * 0.95, -math.pi * 0.05), rng.uniform(120, 250),
          rng.choice([PINK, WHITE, RED]), rng.randint(0, 2), rng.uniform(0, 6.28), rng.uniform(-9, 9))
         for _ in range(26)]


_CACHE = {}


def _card_layer(card=None, bump=0):
    """Karte + Glühen als Vollbild-Ebene; ohne Argumente gecacht (ruhende Karte)."""
    if card is None and "rest" in _CACHE:
        return _CACHE["rest"]
    c = card if card is not None else _CARD
    layer = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    layer.alpha_composite(c, (int(CX - c.width / 2), int(CCY + bump - c.height / 2)))
    a = layer.split()[3].point(lambda v: v // 2)
    g = Image.merge("RGBA", [Image.new("L", (W, H), col) for col in RED] + [a])
    out = g.filter(ImageFilter.GaussianBlur(30))
    out.alpha_composite(layer)
    if card is None:
        _CACHE["rest"] = out
    return out


def render(t):
    img = background()

    # Karte: Pop mit Drehung
    k = clamp01(t / 0.13)
    s = 0.5 + 0.5 * ease_back(k)
    ang = (1 - ease_out(k)) * 10
    card = _CARD.resize((max(2, int(_CARD.width * s)), max(2, int(_CARD.height * s))), Image.BICUBIC)
    if ang:
        card = card.rotate(ang, resample=Image.BICUBIC, expand=True)
    # kleiner Ruck, wenn die 0 landet
    bump = 10 * math.sin(clamp01((t - 0.72) / 0.1) * math.pi) if t > 0.72 else 0
    if k >= 1:   # ruhende Karte: vorberechnete Ebene mit Glühen verschieben
        img.alpha_composite(_card_layer(), (0, int(bump)))
    else:
        img.alpha_composite(_card_layer(card, 0))

    def P(x, y):   # Position mit der Karte mitskalieren
        return (CX + (x - CX) * s, CCY + bump + (y - CCY) * s)

    # Kleine Zeile oben
    k = clamp01((t - 0.04) / 0.1)
    if k > 0:
        e = ease_back(k)
        glow_text(img, (CX, 205 - (1 - e) * 40), "Dein 2026 Rückblick",
                  font(F_IT, max(4, 50 * e)), alpha=min(1, k * 2), blur=10)

    if k <= 0 or s < 0.75:
        return vignette(img, 0.5)

    # Label, Wort für Wort mit Fallen + Drehen
    for i, (word, y) in enumerate((("Minuten", 400), ("gezweifelt", 470))):
        kk = clamp01((t - 0.08 - i * 0.05) / 0.1)
        if kk > 0:
            e = ease_back(kk)
            glow_text(img, P(CX, y - (1 - e) * 70), word, font(F_BOLD_IT, max(4, 66 * s)),
                      angle=(1 - e) * (-20 if i else 20), alpha=min(1, kk * 2), blur=10)

    # Zähler: beschleunigt und bremst (smooth), kleiner Pop am Ende
    kc = clamp01((t - 0.12) / 0.38)
    n = int(round(TARGET * smooth(kc)))
    land = clamp01((t - 0.5) / 0.08)
    pop = 1 + 0.12 * math.sin(land * math.pi)
    struck = clamp01((t - 0.57) / 0.07)
    num_alpha = 1 - 0.45 * struck
    glow_text(img, P(CX, 640), de_num(n), font(F_BOLD, max(4, 118 * s * pop)),
              alpha=num_alpha, blur=14)

    # roter Strich wird von links nach rechts gezogen
    if struck > 0:
        x0, y0, x1, y1 = CX - 230, 655, CX + 230, 615
        xe = x0 + (x1 - x0) * ease_out(struck)
        ye = y0 + (y1 - y0) * ease_out(struck)

        def strich(d):
            d.line((x0, y0, xe, ye), fill=DARK, width=26)
            d.line((x0, y0, xe, ye), fill=RED, width=16)
            d.ellipse((xe - 8, ye - 8, xe + 8, ye + 8), fill=RED)
            d.ellipse((x0 - 8, y0 - 8, x0 + 8, y0 + 8), fill=RED)
        glow_shape(img, strich, blur=10)

    # "0" springt von unten hoch
    k0 = clamp01((t - 0.66) / 0.13)
    if k0 > 0:
        e = ease_back(k0)
        # Konfetti
        kf = clamp01((t - 0.7) / 0.3)
        if kf > 0:
            cf = Image.new("RGBA", (W, H), (0, 0, 0, 0))
            d = ImageDraw.Draw(cf)
            for ang0, dist, col, shape, rot, spin in _CONF:
                r = dist * ease_out(kf)
                x = CX + math.cos(ang0) * r
                y = 830 + math.sin(ang0) * r * 0.8 + 140 * kf * kf
                al = int(255 * (1 - smooth((kf - 0.6) / 0.4)))
                if shape == 0:
                    d.ellipse((x - 7, y - 7, x + 7, y + 7), fill=col + (al,))
                else:
                    a2 = rot + spin * kf
                    dx, dy = math.cos(a2) * 12, math.sin(a2) * 12
                    d.line((x - dx, y - dy, x + dx, y + dy), fill=col + (al,), width=6)
            img.alpha_composite(cf)
        glow_text(img, (CX, 840 + (1 - e) * 160), "0", font(F_BOLD, max(4, 220 * e)),
                  angle=(1 - e) * -30, alpha=min(1, k0 * 2.5), blur=20)

    return vignette(img, 0.5)
