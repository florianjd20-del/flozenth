# Auto-Edits: BMW M3 und LaFerrari (Blender 5.3)


Neu: LaFerrari auf Schneepass und im Tunnel mit 60 fps, siehe `schneepass/`.
Hochkant-Video 9:16, 30 fps, 26,9 s, fünf Einstellungen mit harten Schnitten bei 3,4 / 6,9 / 11,9 / 21,9 s.

| Einstellung | `SHOT` | Modus | Bilder | Ordner |
|---|---|---|---|---|
| Front, Viewport-Look | `0` | `clay` | 0-101 | `k0` |
| Überholen, Viewport-Look | `A` | `clay` | 31-135 | `kA` |
| Überholen | `A` | `final` | 0-149 | `nA` |
| Schwenk um die Front | `B` | `final` | 0-300 | `nB` |
| Heck | `C` | `final` | 0-149 | `nC` |

- `m3-ueberholen.blend`: fertige Szene der Einstellung `A`, Texturen eingepackt.
- `laferrari-heck.blend`: Einstellung `C` mit dem LaFerrari.
- Auto wählen mit `HERO=m3` (Standard) oder `HERO=laferrari LAFERRARI=/pfad/lf.blend`, bei `scene.py` und `edit.py`. `edit.py` liest Bilder aus `BILDER=ordner` und schreibt `out/$NAME.mp4`.
- `scene.py`: baut jede Einstellung. Aufruf: `SHOT=B M3=/pfad/m3b.blend blender -b -P scene.py -- final 0 301 1 /pfad/nB 540 12`. Endet der Ausgabepfad auf `.blend`, wird die Szene gespeichert statt gerendert.
- `m3_vorbereiten_1.py`, `m3_vorbereiten_2.py`: bereiten das Automodell vor (drehbare Räder, Scheiben, Rücklichter).
- `laferrari_vorbereiten.py`: bereitet den LaFerrari vor. Aufruf: `blender -b -P laferrari_vorbereiten.py -- scene.gltf lf.blend`.
- `sound.py`: eigener Beat und Fahrgeräusch.
- `edit.py`, `gradelib.py`: Schnitt und Farblook.

## Quellen

"2021 BMW M3 Competition" von supercarmodels, https://sketchfab.com/3d-models/2021-bmw-m3-competition-a9027a26b7ee4da4b564d939b6c27559, Lizenz CC BY 4.0.
Geändert: Lackfarbe, Leuchten, Scheiben, Kennzeichen, drehbare Räder.

"Ferrari Laferrari | www.vecarz.com" von vecarz, https://sketchfab.com/3d-models/ferrari-laferrari-wwwvecarzcom-979f7085012e4d6399f38de3f9c39012, Lizenz CC BY 4.0.
Geändert: Größe, Lackfarbe, Leuchten, Scheiben, drehbare Räder.
