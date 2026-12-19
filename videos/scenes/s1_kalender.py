"""Szene 1: „Nicht mit nach 2027:“ – Abreißkalender läuft bis „31 DEZ“."""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from rot_style import *  # noqa: F401,F403

DURATION = 3.0

MONTHS = ["JAN", "FEB", "MÄR", "APR", "MAI", "JUN",
          "JUL", "AUG", "SEP", "OKT", "NOV", "DEZ"]
DAYS = [31, 28, 31, 30, 31, 30, 31, 31, 30, 31, 30, 31]

CX, CY = 350, 720          # Mitte des Kalenders
CW, CH = 380, 420             # Kalendergröße
HEAD = 90                     # roter Kopfstreifen
PAGE_W, PAGE_H = CW - 40, CH - HEAD - 30

F_MON = font(F_BOLD, 64)
F_DAY = font(F_BOLD, 190)
F_TOP = F_BOLD_IT
F_BIG = F_BOLD

T0, STEP, FLY = 0.0, 0.04, 0.13   # Blatt i fliegt ab T0+i*STEP für FLY
LAND = T0 + 10 * STEP + 0.05         # Moment, in dem „31 DEZ“ frei liegt


def _page(i):
    """Ein Kalenderblatt als eigenes kleines Bild."""
    pg = Image.new("RGBA", (PAGE_W, PAGE_H), (0, 0, 0, 0))
    d = ImageDraw.Draw(pg)
    d.rounded_rectangle((0, 0, PAGE_W - 1, PAGE_H - 1), 18, fill=PINK + (255,))
    # Perforation oben
    for x in range(14, PAGE_W - 10, 22):
        d.ellipse((x, 6, x + 8, 14), fill=DEEP + (255,))
    d.text((PAGE_W // 2, 70), MONTHS[i], font=F_MON, fill=RED, anchor="mm")
    d.line((40, 112, PAGE_W - 40, 112), fill=RED, width=4)
    d.text((PAGE_W // 2, 222), str(DAYS[i]), font=F_DAY, fill=DEEP, anchor="mm")
    return pg


PAGES = [_page(i) for i in range(12)]


def _calendar_body(img, s):
    """Kalenderrahmen mit Kopf und Ringen, s = Skalierung um die Mitte."""
    def box(x0, y0, x1, y1):
        return (CX + (x0 - CX) * s, CY + (y0 - CY) * s,
                CX + (x1 - CX) * s, CY + (y1 - CY) * s)

    left, top = CX - CW // 2, CY - CH // 2

    def draw(d):
        d.rounded_rectangle(box(left, top, left + CW, top + CH), int(30 * s), fill=DEEP + (255,))
        d.rounded_rectangle(box(left, top, left + CW, top + HEAD), int(30 * s), fill=RED + (255,))
        d.rectangle(box(left, top + HEAD - 30, left + CW, top + HEAD), fill=RED + (255,))
    glow_shape(img, draw, blur=22)
    d = ImageDraw.Draw(img)
    for rx in (left + 95, left + CW - 95):
        d.rounded_rectangle(box(rx - 12, top - 34, rx + 12, top + 40), int(12 * s), fill=PINK + (255,))
        d.ellipse(box(rx - 6, top + 28, rx + 6, top + 40), fill=DARK + (255,))


def _paste_page(img, i, s, dx=0.0, dy=0.0, ang=0.0, alpha=1.0):
    pg = PAGES[i]
    if s != 1.0:
        pg = pg.resize((max(1, int(PAGE_W * s)), max(1, int(PAGE_H * s))), Image.BILINEAR)
    if ang:
        pg = pg.rotate(ang, expand=True, resample=Image.BILINEAR)
    if alpha < 1.0:
        a = pg.split()[3].point(lambda v: int(v * clamp01(alpha)))
        pg.putalpha(a)
    pcx = CX
    pcy = CY + (HEAD + 10) / 2 * s
    img.alpha_composite(pg, (int(pcx + dx - pg.width / 2), int(pcy + dy - pg.height / 2)))


TX = 350  # Textmitte (Safe Zone: rechts frei bis x=620)


def render(t):
    img = background()

    # Kalender ist ab dem ersten Bild da und „ploppt“ beim Stoppen kurz
    s = 1.0 + 0.07 * math.sin(math.pi * clamp01((t - LAND) / 0.08))
    _calendar_body(img, s)

    # oberstes noch liegendes Blatt
    top_i = 11
    for i in range(11):
        if t <= T0 + i * STEP:
            top_i = i
            break
    _paste_page(img, top_i, s)

    # fliegende Blätter (Jan..Nov), deterministisch
    for i in range(11):
        k = (t - (T0 + i * STEP)) / FLY
        if 0 < k < 1:
            side = -1 if i % 2 == 0 else 1
            e = k * k
            dx = side * (60 + 520 * e) + side * 30 * math.sin(i * 1.7)
            dy = -40 * math.sin(math.pi * k) - 900 * e + 200 * k
            ang = side * -(25 + 160 * e) + (i * 7 % 15)
            _paste_page(img, i, s * (1 - 0.25 * k), dx, dy, ang, 1.0 - smooth((k - 0.6) / 0.4))

    # kleine Fetzen/Funken beim Landen
    rng = random.Random(11)
    kk = (t - LAND) / 0.25
    if 0 < kk < 1:
        d = ImageDraw.Draw(img)
        for _ in range(14):
            a = rng.uniform(math.pi * 1.05, math.pi * 1.95)
            v = rng.uniform(160, 300)
            r = rng.uniform(4, 9) * (1 - kk)
            x = CX + math.cos(a) * v * ease_out(kk) * 1.4
            y = CY - CH / 2 + 30 + math.sin(a) * v * ease_out(kk)
            d.ellipse((x - r, y - r, x + r, y + r), fill=PINK + (int(255 * (1 - kk)),))

    # Text – Hook steht ab dem ersten Bild groß da (kein Einblenden)
    wob = 3.0 * math.sin(t * 2 * math.pi * 1.5)
    glow_text(img, (TX, 205), "Nicht mit nach", font(F_BOLD_IT, 68), angle=-wob * 0.5, blur=12)
    # „2027:“ pulsiert im Takt der fliegenden Blätter, beim Landen ein großer Pop
    pulse = 1.0 + 0.04 * abs(math.sin(math.pi * clamp01(t / LAND) * 5.5))
    land_pop = 0.14 * math.sin(math.pi * clamp01((t - LAND) / 0.14))
    glow_text(img, (TX, 345), "2027:", font(F_BOLD, 180 * (pulse + land_pop)),
              angle=wob, blur=18)
    return vignette(img, 0.45)
