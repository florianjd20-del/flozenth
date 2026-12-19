"""Gemeinsamer Stil-Baukasten für das Video "Was ich 2026 zurücklasse".

Stil: monochrom rot, große Serifenschrift (Caladea), Glühen, Filmkorn,
Vignette. Format 720x1280 (9:16), 24 fps.

Jede Szene ist ein Modul in videos/scenes/ mit:
    DURATION = <Sekunden>
    def render(t: float) -> PIL.Image (RGBA, W x H)   # t läuft von 0.0 bis 1.0
"""
import math
import random
from PIL import Image, ImageChops, ImageDraw, ImageFilter, ImageFont

W, H, FPS = 720, 1280, 24

FONT_DIR = "/usr/share/fonts/truetype/crosextra/"
F_REG = FONT_DIR + "Caladea-Regular.ttf"
F_IT = FONT_DIR + "Caladea-Italic.ttf"
F_BOLD = FONT_DIR + "Caladea-Bold.ttf"
F_BOLD_IT = FONT_DIR + "Caladea-BoldItalic.ttf"

# Farbpalette – nur diese Farben verwenden
DARK = (70, 4, 12)       # Rand / Schatten
MID = (150, 10, 28)      # Hintergrund Mitte
DEEP = (110, 6, 20)      # Flächen, dunkler als MID
RED = (215, 25, 45)      # Akzent, Objekte
PINK = (255, 205, 210)   # helle Objekte, Linien
WHITE = (255, 240, 240)  # Text


def clamp01(t):
    return max(0.0, min(1.0, t))


def smooth(t):
    """Weiches Ein-/Ausblenden 0..1."""
    t = clamp01(t)
    return t * t * (3 - 2 * t)


def ease_back(t):
    """Überschwingen ("Pop") 0..1, kurz über 1 hinaus."""
    t = clamp01(t)
    c = 1.70158
    return 1 + (c + 1) * (t - 1) ** 3 + c * (t - 1) ** 2


def ease_out(t):
    t = clamp01(t)
    return 1 - (1 - t) ** 3


def font(path, size):
    return ImageFont.truetype(path, max(1, int(size)))


def _radial(c_in, c_out):
    small = Image.new("RGB", (72, 128))
    px = small.load()
    for y in range(128):
        for x in range(72):
            d = math.hypot((x - 36) / 36, (y - 60) / 64)
            k = min(1, d ** 1.4)
            px[x, y] = tuple(int(c_in[i] * (1 - k) + c_out[i] * k) for i in range(3))
    return small.resize((W, H), Image.BICUBIC).convert("RGBA")


_BG = _radial(MID, DARK)
_VIGNETTE = _radial((255, 255, 255), (90, 90, 90)).convert("L")


def background():
    """Neuer Hintergrund (rot, Vignette). Gibt eine RGBA-Kopie zurück."""
    return _BG.copy()


def vignette(img, strength=0.6):
    """Dunkelt die Ränder eines beliebigen Bildes ab (z. B. nach Mustern)."""
    dark = Image.new("RGBA", (W, H), DARK + (255,))
    mask = _VIGNETTE.point(lambda v: int((255 - v) * strength * 1.6))
    return Image.composite(dark, img, mask)


def glow_text(img, xy, text, fnt, fill=WHITE, glow=RED, anchor="mm",
              angle=0.0, alpha=1.0, blur=14):
    """Text mit weichem roten Glühen auf img (RGBA, wird verändert)."""
    if alpha <= 0:
        return
    layer = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    ImageDraw.Draw(layer).text(xy, text, font=fnt,
                               fill=tuple(fill) + (int(255 * clamp01(alpha)),),
                               anchor=anchor)
    if angle:
        layer = layer.rotate(angle, center=xy, resample=Image.BICUBIC)
    a = layer.split()[3]
    g = Image.merge("RGBA", [Image.new("L", (W, H), c) for c in glow] + [a])
    img.alpha_composite(g.filter(ImageFilter.GaussianBlur(blur)))
    img.alpha_composite(layer)


def glow_shape(img, draw_fn, blur=18):
    """Zeichnet eine Form mit Glühen. draw_fn(draw) zeichnet auf eine leere RGBA-Ebene."""
    layer = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    draw_fn(ImageDraw.Draw(layer))
    img.alpha_composite(layer.filter(ImageFilter.GaussianBlur(blur)))
    img.alpha_composite(layer)


_rng = random.Random(3)
_GRAIN = [Image.effect_noise((W, H), 28).convert("L").point(lambda v: 200 + v // 5)
          for _ in range(6)]


def finish(img, frame_index):
    """Filmkorn drauf, RGB zurück. Wird nur beim Zusammenbau aufgerufen."""
    rgb = img.convert("RGB")
    g = _GRAIN[frame_index % len(_GRAIN)]
    return Image.blend(rgb, ImageChops.multiply(rgb, Image.merge("RGB", (g, g, g))), 0.5)
