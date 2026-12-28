"""Musikvideo "Rote Rose" – eine durchgehende Szene, im Takt (~129 BPM).

Ablauf (Sekunden):
  0.0– 3.7  Tintenlinie zeichnet Stiel und Blätter
  3.7– 7.0  Rose blüht Schicht für Schicht auf
  7.0–10.6  Blütenblätter lösen sich und werden zu Schmetterlingen
 10.6–14.0  Schmetterlinge formen ein Herz, das im Takt schlägt
 14.0–17.4  Herz zerfällt zu Blütenregen, eine Rose bleibt
Weiche Übergänge, keine Blitze.
"""
import math
import os
import random
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _kopf  # noqa: F401
from rot_style import *  # noqa: F401,F403

DURATION = 17.4
BEAT, PHASE = 60 / 129.2, 0.44
CX, CY = 340, 560            # Blütenmitte (Safe Zone)
STIEL_UNTEN = 980


def puls(sec, breite=0.12):
    """1.0 genau auf dem Beat, fällt danach schnell ab."""
    if sec < PHASE:
        return 0.0
    return math.exp(-((sec - PHASE) % BEAT) / breite)


def fenster(sec, a, b, rand=0.4):
    """Sichtbarkeit 0..1 für den Abschnitt [a, b] mit weichen Rändern."""
    return smooth((sec - a + rand) / rand) * (1 - smooth((sec - b) / rand))


# ---------- Stiel ----------
def _stiel_punkte(n=80):
    pts = []
    for i in range(n + 1):
        u = i / n
        y = STIEL_UNTEN - u * (STIEL_UNTEN - CY - 40)
        x = CX + math.sin(u * 3.2) * 38 * (1 - u)
        pts.append((x, y))
    return pts


STIEL = _stiel_punkte()


def _blatt(d, x, y, laenge, winkel, fuellung):
    a = math.radians(winkel)
    pts = []
    for k in range(21):
        u = k / 20
        breite = math.sin(u * math.pi) * laenge * 0.32
        for s in ((1,) if k < 21 else ()):
            pass
        px, py = u * laenge, breite
        pts.append((px, py))
    pts += [(px, -py) for px, py in reversed(pts)]
    pts = [(x + px * math.cos(a) - py * math.sin(a), y + px * math.sin(a) + py * math.cos(a)) for px, py in pts]
    d.polygon(pts, fill=fuellung)


def zeichne_stiel(img, sec, sicht):
    if sicht <= 0:
        return
    lay = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(lay)
    fort = ease_out(sec / 3.0)
    n = max(2, int(len(STIEL) * fort))
    a = int(255 * sicht)
    d.line(STIEL[:n], fill=PINK + (a,), width=9, joint="curve")
    # Tintenspitze glüht
    if fort < 0.999:
        x, y = STIEL[n - 1]
        d.ellipse((x - 10, y - 10, x + 10, y + 10), fill=WHITE + (a,))
    # Blätter wachsen nacheinander
    for k, (u, w, l) in enumerate(((0.28, -35, 120), (0.5, 205, 105), (0.68, -20, 80))):
        g = ease_back((sec - 1.0 - k * 0.45) / 0.5)
        if g > 0 and fort > u:
            x, y = STIEL[int(u * (len(STIEL) - 1))]
            _blatt(d, x, y, l * g, w, RED + (a,))
    glow_auf(img, lay, 14 + 10 * puls(sec))


def glow_auf(img, lay, blur):
    img.alpha_composite(lay.filter(ImageFilter.GaussianBlur(blur)))
    img.alpha_composite(lay)


# ---------- Rose ----------
_rng = random.Random(5)
SCHICHTEN = [(6, 175, 0), (5, 140, 36), (5, 105, 10), (4, 72, 50), (3, 42, 20)]  # Blätter, Radius, Drehung
BLAETTER = []  # (schicht, winkel, radius)
for s, (anz, r, dreh) in enumerate(SCHICHTEN):
    for k in range(anz):
        BLAETTER.append((s, dreh + k * 360 / anz + _rng.uniform(-8, 8), r))


def _bluetenblatt(d, cx, cy, winkel, radius, offen, farbe, a):
    """Tropfenförmiges Blatt von der Mitte nach außen."""
    w = math.radians(winkel)
    laenge = radius * (0.35 + 0.65 * offen)
    breite = radius * 1.05 * (0.55 + 0.45 * offen)
    pts = []
    for k in range(25):
        u = k / 24
        r = laenge * u
        b = math.sin(u * math.pi * 0.92 + 0.08) ** 0.45 * breite * 0.5 * u ** 0.35
        pts.append((r, b))
    pts += [(r, -b) for r, b in reversed(pts)]
    d.polygon([(cx + r * math.cos(w) - b * math.sin(w), cy + r * math.sin(w) + b * math.cos(w))
               for r, b in pts], fill=farbe + (a,), outline=DARK + (a,), width=3)


def zeichne_rose(img, sec, sicht, start=3.7, lose=None, skala=1.0, cx=CX, cy=CY):
    """lose(sec, index) -> None oder (x, y, winkel) wenn das Blatt abgelöst ist."""
    if sicht <= 0:
        return
    lay = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(lay)
    a = int(255 * sicht)
    p = 1 + 0.05 * puls(sec)
    farben = [(150, 10, 28), (185, 15, 35), RED, (235, 60, 75), (250, 110, 120)]
    for i, (s, w, r) in enumerate(BLAETTER):
        tt = (sec - start - s * 0.55) / 0.7
        if tt <= 0:
            continue
        offen = ease_back(tt)
        if lose and lose(sec, i) is not None:
            continue
        _bluetenblatt(d, cx, cy, w + sec * 6 * (s % 2 * 2 - 1), r * skala * p, min(offen, 1.08), farben[s], a)
    # Spirale in der Mitte (Rosenknospe)
    sp = [(cx + math.cos(k * 0.5) * k * 0.9 * skala, cy + math.sin(k * 0.5) * k * 0.9 * skala) for k in range(36)]
    if any(ease_back((sec - start) / 0.7) > 0 for _ in [0]) and sec > start:
        d.line(sp, fill=DARK + (a,), width=4)
    glow_auf(img, lay, 16 + 14 * puls(sec))


# ---------- Schmetterlinge ----------
N_FALTER = len(BLAETTER)
_frng = random.Random(9)
FALTER = [dict(phase=_frng.uniform(0, 6.28), rad=_frng.uniform(140, 300), speed=_frng.uniform(0.6, 1.1),
               los=7.0 + i * 0.12) for i in range(N_FALTER)]


def herz_punkt(i, n, skala):
    t = i / n * 2 * math.pi
    x = 16 * math.sin(t) ** 3
    y = -(13 * math.cos(t) - 5 * math.cos(2 * t) - 2 * math.cos(3 * t) - math.cos(4 * t))
    return CX + x * skala, CY + 10 + y * skala


def _falter(d, x, y, groesse, flap, winkel, farbe, a):
    w = math.radians(winkel)
    def tr(px, py):
        return (x + px * math.cos(w) - py * math.sin(w), y + px * math.sin(w) + py * math.cos(w))
    sx = max(0.15, abs(math.cos(flap)))
    for seite in (-1, 1):
        for oy, rr in ((-0.35, 0.55), (0.3, 0.38)):
            cxw, cyw = seite * groesse * 0.45 * sx, oy * groesse
            pts = [tr(cxw + math.cos(t) * groesse * rr * sx, cyw + math.sin(t) * groesse * rr * 0.8)
                   for t in [k / 12 * 2 * math.pi for k in range(12)]]
            d.polygon(pts, fill=farbe + (a,))
    d.line([tr(0, -groesse * 0.6), tr(0, groesse * 0.6)], fill=DARK + (a,), width=4)


def blatt_position(i):
    s, w, r = BLAETTER[i]
    wr = math.radians(w)
    return CX + math.cos(wr) * r * 0.6, CY + math.sin(wr) * r * 0.6


def falter_lage(sec, i):
    f = FALTER[i]
    x0, y0 = blatt_position(i)
    tf = sec - f["los"]
    # Schwarm: Kreisbahnen um die Mitte
    ang = f["phase"] + tf * f["speed"] * 2.2
    sx = CX + math.cos(ang) * f["rad"] * 0.85
    sy = CY + math.sin(ang * 1.3) * f["rad"] * 0.75
    k = ease_out(tf / 1.2)
    x, y = x0 + (sx - x0) * k, y0 + (sy - y0) * k
    # Herz bilden ab 10.6 s
    h = ease_out((sec - 10.6 - i * 0.02) / 1.4)
    if h > 0:
        hx, hy = herz_punkt(i, N_FALTER, 15 * (1 + 0.08 * puls(sec, 0.15)))
        x, y = x + (hx - x) * h, y + (hy - y) * h
    return x, y, h


def zeichne_falter(img, sec, sicht):
    if sicht <= 0:
        return
    lay = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(lay)
    a = int(255 * sicht)
    for i in range(N_FALTER):
        if sec < FALTER[i]["los"]:
            continue
        x, y, h = falter_lage(sec, i)
        flap = sec * (14 - 8 * h) + FALTER[i]["phase"]
        g = 40 + 8 * puls(sec)
        _falter(d, x, y, g, flap, math.sin(sec * 2 + i) * 25 * (1 - h), PINK if i % 3 else WHITE, a)
    # Herzfläche füllt sich, wenn alle Falter am Platz sind
    voll = smooth((sec - 12.0) / 0.8) * sicht
    if voll > 0:
        sk = 15 * (1 + 0.08 * puls(sec, 0.15))
        pts = [herz_punkt(k, 80, sk * 0.93) for k in range(80)]
        d.polygon(pts, fill=RED + (int(200 * voll),))
    glow_auf(img, lay, 14 + 18 * puls(sec))


# ---------- Blütenregen ----------
_rrng = random.Random(14)
REGEN = [dict(x=_rrng.uniform(60, 620), v=_rrng.uniform(220, 420), dreh=_rrng.uniform(-200, 200),
              start=14.0 + _rrng.uniform(0, 1.2), s=_rrng.uniform(14, 28), w0=_rrng.uniform(0, 360),
              hx=None) for _ in range(70)]
for k, r in enumerate(REGEN):  # Startpunkt auf dem Herz
    r["hx"], r["hy"] = herz_punkt(k, len(REGEN), 15)


def zeichne_regen(img, sec):
    lay = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(lay)
    for r in REGEN:
        tt = sec - r["start"]
        if tt < 0:
            continue
        x = r["hx"] + (r["x"] - r["hx"]) * ease_out(tt / 1.5) + math.sin(tt * 3 + r["w0"]) * 25
        y = r["hy"] + r["v"] * tt * tt * 0.5 + 40 * tt
        if y > H + 40:
            continue
        w = math.radians(r["w0"] + r["dreh"] * tt)
        s = r["s"]
        pts = [(x + math.cos(w + t) * s * (1 if k % 2 else 0.45), y + math.sin(w + t) * s * 0.6)
               for k, t in enumerate([j / 8 * 2 * math.pi for j in range(8)])]
        a = int(255 * (1 - smooth((sec - 16.8) / 0.6)))
        d.polygon(pts, fill=(RED if r["v"] > 320 else PINK) + (a,))
    glow_auf(img, lay, 10)


def render(t):
    sec = t * DURATION
    img = background()
    # Hintergrund atmet im Takt (dezent, kein Blitz)
    glanz = Image.new("RGBA", (W, H), (255, 60, 80, int(26 * puls(sec, 0.2))))
    img.alpha_composite(glanz)
    img = vignette(img, 0.35)

    # 1+2: Stiel + Rose bis 10.6 s, Blätter lösen sich ab 7.0 s
    sicht1 = fenster(sec, -1, 10.6, 0.6)
    zeichne_stiel(img, sec, sicht1)
    lose = lambda s, i: True if s >= FALTER[i]["los"] else None
    zeichne_rose(img, sec, sicht1, lose=lose)
    # 3+4: Schmetterlinge und Herz 7.0–14.2 s
    zeichne_falter(img, sec, fenster(sec, 7.0, 14.2, 0.4))
    # 5: Blütenregen, neue Rose wächst klein nach
    if sec > 13.9:
        zeichne_regen(img, sec)
        zeichne_rose(img, sec, smooth((sec - 14.8) / 0.6), start=14.8, skala=0.75, cx=CX, cy=CY + 40)
    # Ganz am Anfang aus Schwarz einblenden, am Ende weich ausblenden
    dunkel = max(1 - smooth(sec / 0.6), smooth((sec - 16.7) / 0.7))
    if dunkel > 0:
        img.alpha_composite(Image.new("RGBA", (W, H), (20, 0, 4, int(255 * dunkel))))
    return img
