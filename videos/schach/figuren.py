"""Flache Schachfiguren als Polygone, passend zum roten Stil.

draw_piece(d, art, cx, boden_y, hoehe, fill, outline=None, width=0, kipp=0)
    art: "bauer", "turm", "laeufer", "springer", "dame", "koenig"
    cx, boden_y: Mitte unten (Standfläche), hoehe in Pixeln
    kipp: Drehwinkel in Grad um den Fußpunkt (für umfallende Figuren)
"""
import math

# Umrisse in Einheiten: x von -0.5..0.5 (Breite relativ zur Höhe), y von 0 (Boden) bis 1 (Spitze)
_BASE = [(-0.32, 0.0), (0.32, 0.0), (0.32, 0.07), (0.24, 0.12), (-0.24, 0.12), (-0.32, 0.07)]

_SHAPES = {
    "bauer": [
        _BASE,
        [(-0.20, 0.12), (0.20, 0.12), (0.10, 0.50), (-0.10, 0.50)],
        [(-0.16, 0.50), (0.16, 0.50), (0.16, 0.55), (-0.16, 0.55)],
        ("kreis", 0.0, 0.70, 0.17),
    ],
    "turm": [
        _BASE,
        [(-0.22, 0.12), (0.22, 0.12), (0.18, 0.78), (-0.18, 0.78)],
        [(-0.26, 0.78), (0.26, 0.78), (0.26, 1.0), (0.15, 1.0), (0.15, 0.92), (0.06, 0.92),
         (0.06, 1.0), (-0.06, 1.0), (-0.06, 0.92), (-0.15, 0.92), (-0.15, 1.0), (-0.26, 1.0)],
    ],
    "laeufer": [
        _BASE,
        [(-0.17, 0.12), (0.17, 0.12), (0.09, 0.50), (-0.09, 0.50)],
        [(-0.16, 0.50), (0.16, 0.50), (0.16, 0.55), (-0.16, 0.55)],
        [(-0.17, 0.62), (-0.12, 0.78), (0.0, 0.93), (0.12, 0.78), (0.17, 0.62), (0.0, 0.55)],
        ("kreis", 0.0, 0.97, 0.045),
    ],
    "springer": [
        _BASE,
        [(-0.22, 0.12), (0.24, 0.12), (0.20, 0.30), (0.26, 0.55), (0.18, 0.80), (0.05, 0.95),
         (-0.02, 1.0), (-0.06, 0.92), (-0.20, 0.84), (-0.32, 0.70), (-0.34, 0.62), (-0.26, 0.58),
         (-0.12, 0.62), (-0.02, 0.56), (-0.20, 0.36)],
    ],
    "dame": [
        _BASE,
        [(-0.20, 0.12), (0.20, 0.12), (0.10, 0.62), (-0.10, 0.62)],
        [(-0.18, 0.62), (0.18, 0.62), (0.18, 0.67), (-0.18, 0.67)],
        [(-0.14, 0.67), (0.14, 0.67), (0.24, 0.90), (0.12, 0.80), (0.0, 0.92), (-0.12, 0.80), (-0.24, 0.90)],
        ("kreis", 0.0, 0.95, 0.05),
    ],
    "koenig": [
        _BASE,
        [(-0.20, 0.12), (0.20, 0.12), (0.11, 0.64), (-0.11, 0.64)],
        [(-0.19, 0.64), (0.19, 0.64), (0.19, 0.69), (-0.19, 0.69)],
        [(-0.13, 0.69), (0.13, 0.69), (0.19, 0.82), (-0.19, 0.82)],
        [(-0.035, 0.82), (0.035, 0.82), (0.035, 0.88), (0.10, 0.88), (0.10, 0.94), (0.035, 0.94),
         (0.035, 1.0), (-0.035, 1.0), (-0.035, 0.94), (-0.10, 0.94), (-0.10, 0.88), (-0.035, 0.88)],
    ],
}


def draw_piece(d, art, cx, boden_y, hoehe, fill, outline=None, width=0, kipp=0.0, spiegeln=False):
    a = math.radians(kipp)
    ca, sa = math.cos(a), math.sin(a)
    sx = -1 if spiegeln else 1

    def tr(x, y):
        px, py = x * hoehe * sx, -y * hoehe
        return (cx + px * ca - py * sa, boden_y + px * sa + py * ca)

    for teil in _SHAPES[art]:
        if isinstance(teil, tuple) and teil[0] == "kreis":
            _, x, y, r = teil
            mx, my = tr(x, y)
            rr = r * hoehe
            d.ellipse((mx - rr, my - rr, mx + rr, my + rr), fill=fill, outline=outline, width=width)
        else:
            d.polygon([tr(x, y) for x, y in teil], fill=fill, outline=outline, width=width)


def brett(d, x0, y0, felder_x, felder_y, feld, hell, dunkel, versatz=0):
    """Flaches Schachbrett-Raster ab (x0, y0)."""
    for j in range(felder_y):
        for i in range(felder_x):
            c = hell if (i + j + versatz) % 2 == 0 else dunkel
            d.rectangle((x0 + i * feld, y0 + j * feld, x0 + (i + 1) * feld, y0 + (j + 1) * feld), fill=c)
