"""Spricht den Schach-Sprechtext mit der KI-Stimme (XTTS-v2, Stimm-Klon) und
passt die Szenenlängen an.

    python vertonen.py <referenz-stimme.mp3>

Braucht: coqui-tts[codec], torch (CPU reicht). Ergebnis: sprache.wav + timing.json
im Ordner videos/schach/. Die Szenen lesen ihre Länge aus timing.json.
"""
import json
import os
import subprocess
import sys
import tempfile

import numpy as np
import soundfile as sf

HIER = os.path.dirname(os.path.abspath(__file__))
SATZE = [
    ("s1_stadt", "In dieser Stadt spielen alle Schach."),
    ("s2_baecker", "Der Bäcker schiebt jeden Morgen einen Bauern vor."),
    ("s3_ampel", "An der Ampel springt jeder im L."),
    ("s4_smalltalk", "Selbst beim Smalltalk tickt die Uhr."),
    ("s5_koenig", ["Nur ich spiel nicht mit.", "Schach und matt."]),
]
PAUSE_IN_SZENE = 0.6   # Pause zwischen zwei Sätzen derselben Szene
VOR, NACH = 0.35, 0.55        # Luft vor / nach jedem Satz (Sekunden)
MIN_DAUER = {"s5_koenig": 4.5}  # König braucht Zeit zum Umfallen
SR = 24000


def referenz(mp3):
    """Mono-WAV 24 kHz, lautheitsnormalisiert, die ersten 20 s."""
    out = os.path.join(tempfile.mkdtemp(), "ref.wav")
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", mp3, "-t", "20", "-ac", "1", "-ar", str(SR),
                    "-af", "highpass=f=70,loudnorm", out], check=True)
    return out


def trimmen(wav):
    """Schneidet Gemurmel/Nachhall ab: behält den ersten Sprachblock, der von
    mind. 0,4 s Stille gefolgt wird."""
    f = int(0.05 * SR)
    db = np.array([20 * np.log10(np.sqrt(np.mean(wav[i:i + f] ** 2)) + 1e-9)
                   for i in range(0, len(wav) - f, f)])
    aktiv = db > -45
    if not aktiv.any():
        return wav
    start = int(np.argmax(aktiv))
    still, ende = 0, len(aktiv)
    for k in range(start, len(aktiv)):
        still = 0 if aktiv[k] else still + 1
        if still >= 8:
            ende = k - still + 1
            break
    a, b = max(0, (start - 2) * f), min(len(wav), (ende + 3) * f)
    out = wav[a:b].copy()
    fade = min(len(out), int(0.04 * SR))
    out[-fade:] *= np.linspace(1, 0, fade)
    return out


def sprich(tts, text, ref, versuche=4):
    """Mehrere Versuche, nimmt den, dessen Länge am besten zur Textlänge passt."""
    import torch
    soll = 0.075 * len(text) + 0.3
    beste = None
    for v in range(versuche):
        torch.manual_seed(100 + v)
        wav = trimmen(np.asarray(tts.tts(text=text, speaker_wav=ref, language="de",
                                         split_sentences=False, temperature=0.6), dtype=np.float32))
        abw = abs(len(wav) / SR - soll)
        print(f"   Versuch {v + 1}: {len(wav) / SR:.2f} s (Soll ~{soll:.2f} s)")
        if beste is None or abw < beste[0]:
            beste = (abw, wav)
    return beste[1]


def main(mp3):
    from TTS.api import TTS
    mdir = os.environ.get("XTTS_DIR")  # Ordner mit config.json, model.pth, vocab.json ...
    if mdir:
        tts = TTS(model_path=mdir, config_path=os.path.join(mdir, "config.json")).to("cpu")
    else:
        tts = TTS("tts_models/multilingual/multi-dataset/xtts_v2").to("cpu")
    ref = referenz(mp3)
    stille = lambda s: np.zeros(int(s * SR), dtype=np.float32)
    teile, timing = [], {}
    for name, text in SATZE:
        saetze = text if isinstance(text, list) else [text]
        stuecke = []
        for k, satz in enumerate(saetze):
            if k:
                stuecke.append(stille(PAUSE_IN_SZENE))
            stuecke.append(sprich(tts, satz, ref))
        wav = np.concatenate(stuecke)
        dauer = max(VOR + len(wav) / SR + NACH, MIN_DAUER.get(name, 0))
        rest = dauer - VOR - len(wav) / SR
        teile += [stille(VOR), wav, stille(rest)]
        timing[name] = round(dauer, 3)
        print(f"{name}: {dauer:.2f} s  ({text})")
    sf.write(os.path.join(HIER, "sprache.wav"), np.concatenate(teile), SR)
    with open(os.path.join(HIER, "timing.json"), "w") as f:
        json.dump(timing, f, indent=1)
    print("gesamt:", round(sum(timing.values()), 2), "s")


if __name__ == "__main__":
    main(sys.argv[1])
