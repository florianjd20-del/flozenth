# M3-Edit (Blender 5.3)

Hochkant-Video 9:16, 30 fps, 26,9 s, fünf Einstellungen mit harten Schnitten bei 3,4 / 6,9 / 11,9 / 21,9 s.

| Einstellung | `SHOT` | Modus | Bilder | Ordner |
|---|---|---|---|---|
| Front, Viewport-Look | `0` | `clay` | 0-101 | `k0` |
| Überholen, Viewport-Look | `A` | `clay` | 31-135 | `kA` |
| Überholen | `A` | `final` | 0-149 | `nA` |
| Schwenk um die Front | `B` | `final` | 0-300 | `nB` |
| Heck | `C` | `final` | 0-149 | `nC` |

- `m3-ueberholen.blend`: fertige Szene der Einstellung `A`, Texturen eingepackt.
- `scene.py`: baut jede Einstellung. Aufruf: `SHOT=B M3=/pfad/m3b.blend blender -b -P scene.py -- final 0 301 1 /pfad/nB 540 12`. Endet der Ausgabepfad auf `.blend`, wird die Szene gespeichert statt gerendert.
- `m3_vorbereiten_1.py`, `m3_vorbereiten_2.py`: bereiten das Automodell vor (drehbare Räder, Scheiben, Rücklichter).
- `sound.py`: eigener Beat und Fahrgeräusch.
- `edit.py`, `gradelib.py`: Schnitt und Farblook.

## Quellen

"2021 BMW M3 Competition" von supercarmodels, https://sketchfab.com/3d-models/2021-bmw-m3-competition-a9027a26b7ee4da4b564d939b6c27559, Lizenz CC BY 4.0.
Geändert: Lackfarbe, Leuchten, Scheiben, Kennzeichen, drehbare Räder.
