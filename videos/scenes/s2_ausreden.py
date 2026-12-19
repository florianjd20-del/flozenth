"""Szene 2: Ausreden fallen in einen roten Mülleimer, Deckel klappt zu,
„Ausreden“ wird durchgestrichen."""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from rot_style import *  # noqa: F401,F403

DURATION = 3.0

TX = 350                      # Textmitte (Safe Zone: rechts frei bis x=620)
# Mülleimer
BX = 350                      # Mitte
B_TOP, B_BOT = 690, 975       # Öffnung / Boden
B_W_TOP, B_W_BOT = 330, 260
LID_W, LID_H = 360, 34

WORDS = [("morgen", 112, -14), ("später", 112, 10),
         ("nächste Woche", 76, -8), ("ab Montag", 100, 12)]
W0, WSTEP = 0.10, 0.165       # Start / Abstand der Wörter
POP, HOLD, FALL = 0.06, 0.035, 0.075
LID_CLOSE = W0 + 3 * WSTEP + POP + HOLD + FALL + 0.01   # ~0.78
STRIKE = LID_CLOSE + 0.06
OPEN = -1.9                  # Deckel offen: nach links weggeklappt


def _rot(px, py, cx, cy, a):
    ca, sa = math.cos(a), math.sin(a)
    return (cx + (px - cx) * ca - (py - cy) * sa, cy + (px - cx) * sa + (py - cy) * ca)


def _bin_body(img, squash):
    l0, r0 = BX - B_W_TOP / 2, BX + B_W_TOP / 2
    l1, r1 = BX - B_W_BOT / 2, BX + B_W_BOT / 2
    top = B_TOP + squash

    def draw(d):
        d.polygon([(l0, top), (r0, top), (r1, B_BOT), (l1, B_BOT)], fill=RED + (255,))
        d.rectangle((l0 - 6, top, r0 + 6, top + 22), fill=DEEP + (255,))
    glow_shape(img, draw, blur=20)
    d = ImageDraw.Draw(img)
    # Rillen
    for k in (-2, -1, 0, 1, 2):
        xt = BX + k * 58
        xb = BX + k * 46
        y0r, y1r = top + 50, B_BOT - 30
        d.polygon([(xt - 11, y0r), (xt + 11, y0r), (xb + 11, y1r), (xb - 11, y1r)],
                  fill=DEEP + (255,))
        d.ellipse((xt - 11, y0r - 11, xt + 11, y0r + 11), fill=DEEP + (255,))
        d.ellipse((xb - 11, y1r - 11, xb + 11, y1r + 11), fill=DEEP + (255,))
    # Fuß
    d.rounded_rectangle((l1 + 10, B_BOT - 8, r1 - 10, B_BOT + 8), 8, fill=DARK + (255,))


def _lid(img, ang):
    """Deckel, Scharnier links an der Öffnung; ang in Radiant (negativ = offen)."""
    hx, hy = BX - B_W_TOP / 2 - 10, B_TOP
    pts = [(hx, hy), (hx + LID_W, hy), (hx + LID_W, hy - LID_H), (hx, hy - LID_H)]
    handle = [(BX - 45, hy - LID_H), (BX + 45, hy - LID_H),
              (BX + 35, hy - LID_H - 26), (BX - 35, hy - LID_H - 26)]
    pts = [_rot(x, y, hx, hy, ang) for x, y in pts]
    handle = [_rot(x, y, hx, hy, ang) for x, y in handle]

    def draw(d):
        d.polygon(handle, fill=DEEP + (255,))
        d.polygon(pts, fill=PINK + (255,))
    glow_shape(img, draw, blur=14)


def render(t):
    img = background()

    # Überschrift „Ausreden“ – ab dem ersten Bild sichtbar, leichter Pop
    k = t / 0.10
    sc = 0.85 + 0.15 * ease_back(k)
    shake = 0.0
    if t > STRIKE:
        shake = 4 * math.sin((t - STRIKE) * 90) * (1 - clamp01((t - STRIKE) / 0.1))
    glow_text(img, (TX, 240), "Ausreden", font(F_BOLD, 116 * sc), angle=shake, blur=16)

    # Deckel: offen (~ -70°), klappt am Ende mit Nachfedern zu
    kc = (t - LID_CLOSE) / 0.09
    if kc <= 0:
        ang = OPEN + 0.04 * math.sin(t * 25)
    else:
        e = ease_back(kc)                 # überschwingt -> prallt nach
        ang = OPEN * (1 - min(e, 1.0)) - 0.12 * max(0.0, e - 1.0) * 3
        ang += 0.08 * math.sin(math.pi * clamp01((t - LID_CLOSE - 0.09) / 0.05))
        ang = min(ang, 0.0)
    _lid(img, ang)

    # Wörter: erscheinen oben mit Pop, fallen dann in den Eimer
    landed = 0
    for i, (word, size, rot) in enumerate(WORDS):
        st = W0 + i * WSTEP
        k = t - st
        if k <= 0:
            continue
        y0 = 440
        if k < POP + HOLD:
            s = ease_back(k / POP)
            y = y0
            ang = rot * smooth(k / POP)
            alpha = smooth(k / POP * 2)
        else:
            kf = clamp01((k - POP - HOLD) / FALL)
            if kf >= 1:
                landed = i + 1
                continue
            s = 1.0 - 0.35 * kf
            y = y0 + (B_TOP + 60 - y0) * kf * kf
            ang = rot + (-1 if i % 2 else 1) * 40 * kf
            alpha = 1.0
        glow_text(img, (TX, y), word, font(F_BOLD_IT, size * max(0.05, s)),
                  angle=ang, alpha=alpha, blur=14)

    # Eimer „schluckt“: kleines Zusammenzucken bei jeder Landung
    squash = 0.0
    for i in range(4):
        land = W0 + i * WSTEP + POP + HOLD + FALL
        squash += 10 * math.sin(math.pi * clamp01((t - land) / 0.06))
    _bin_body(img, squash)

    # Staubwölkchen bei jeder Landung (deterministisch)
    d = ImageDraw.Draw(img)
    for i in range(4):
        land = W0 + i * WSTEP + POP + HOLD + FALL
        kk = (t - land) / 0.14
        if 0 < kk < 1:
            rng = random.Random(40 + i)
            for _ in range(9):
                a = rng.uniform(math.pi * 1.1, math.pi * 1.9)
                v = rng.uniform(60, 140) * ease_out(kk)
                r = rng.uniform(5, 11) * (1 - kk)
                x = BX + math.cos(a) * v * 1.4
                y = B_TOP + math.sin(a) * v
                d.ellipse((x - r, y - r, x + r, y + r), fill=PINK + (int(230 * (1 - kk)),))

    # Durchstreichen von „Ausreden“
    ks = smooth((t - STRIKE) / 0.07)
    if ks > 0:
        fw = font(F_BOLD, 116).getlength("Ausreden")
        x0 = TX - fw / 2 - 10
        x1 = x0 + (fw + 20) * ks
        glow_shape(img, lambda dd: dd.line((x0, 252, x1, 228), fill=PINK + (255,), width=14),
                   blur=12)
    return vignette(img, 0.45)
