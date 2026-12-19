"""Setzt alle Szenen aus videos/scenes/ zu einem Video zusammen.

    python3 videos/build.py              -> videos/zuruecklassen_2026.mp4
    python3 videos/build.py --preview    -> videos/preview.jpg (ein Standbild je Szene)
    python3 videos/build.py --only s3    -> nur Szenen, deren Dateiname "s3" enthält
    python3 videos/build.py --projekt schach   -> Projekt in videos/schach/ (projekt.py:
        ORDER = Szenenliste, OUTPUT = Dateiname, AUDIO = optionale Tonspur, relativ zum Projekt)
"""
import importlib.util
import os
import subprocess
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from PIL import Image  # noqa: E402
from rot_style import FPS, H, W, finish  # noqa: E402

ORDER = ["s1_kalender", "s2_ausreden", "s3_scrollen", "s4_wrapped", "s5_2027"]


def load_module(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def load_scenes(base, order, only=None):
    scenes = []
    for name in order:
        if only and only not in name:
            continue
        path = os.path.join(base, "scenes", name + ".py")
        if not os.path.exists(path):
            print("fehlt:", name)
            continue
        scenes.append((name, load_module(name, path)))
    return scenes


def preview(scenes, out):
    times = (0.15, 0.5, 0.9)
    sheet = Image.new("RGB", (180 * len(times), 320 * len(scenes)))
    for r, (_, mod) in enumerate(scenes):
        for c, t in enumerate(times):
            sheet.paste(finish(mod.render(t), 0).resize((180, 320)), (180 * c, 320 * r))
    sheet.save(out)
    print("Vorschau:", out)


def build(scenes, out, audio=None):
    tmp = tempfile.mkdtemp()
    i = 0
    for name, mod in scenes:
        n = int(mod.DURATION * FPS)
        for k in range(n):
            frame = mod.render(k / max(1, n - 1))
            assert frame.size == (W, H), f"{name}: falsche Größe {frame.size}"
            if k < 3 and i > 0:  # heller Blitz beim Schnitt
                flash = Image.new("RGBA", (W, H), (255, 200, 205, 255))
                frame = Image.blend(frame.convert("RGBA"), flash, 0.5 - k * 0.15)
            finish(frame, i).save(f"{tmp}/{i:04d}.png")
            i += 1
        print(f"{name}: {n} Bilder")
    cmd = ["ffmpeg", "-v", "error", "-y", "-framerate", str(FPS), "-i", f"{tmp}/%04d.png"]
    if audio:
        cmd += ["-i", audio, "-c:a", "aac", "-b:a", "160k", "-shortest"]
    cmd += ["-c:v", "libx264", "-pix_fmt", "yuv420p", "-crf", "20", "-movflags", "+faststart", out]
    subprocess.run(cmd, check=True)
    print("fertig:", out)


if __name__ == "__main__":
    args = sys.argv[1:]
    only = args[args.index("--only") + 1] if "--only" in args else None
    base, order, output, audio = HERE, ORDER, "zuruecklassen_2026.mp4", None
    if "--projekt" in args:
        base = os.path.join(HERE, args[args.index("--projekt") + 1])
        cfg = load_module("projekt", os.path.join(base, "projekt.py"))
        order, output = cfg.ORDER, cfg.OUTPUT
        a = getattr(cfg, "AUDIO", None)
        audio = os.path.join(base, a) if a and os.path.exists(os.path.join(base, a)) else None
    sc = load_scenes(base, order, only)
    if "--preview" in args:
        preview(sc, os.environ.get("PREVIEW", os.path.join(base, "preview.jpg")))
    else:
        build(sc, os.path.join(base, output), audio)
