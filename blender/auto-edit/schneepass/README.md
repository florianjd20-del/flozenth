# LaFerrari: Schneepass und Tunnel (60 fps)

Hochkant-Video 1080×1920, 60 fps, 15,4 s. Erst der bunte Viewport-Look, ab 5,4 s der fertige Film. Alle Schnitte liegen auf dem Takt (144 BPM = 25 Bilder je Schlag).

| `SHOT` | Einstellung | Bilder (`final`) |
|---|---|---|
| `P` | Schneepass von hinten | 0-165 |
| `E` | Tunneleinfahrt | 0-75 |
| `T` | Tunnel, Schwenk von der Decke zum Heck | 0-165 |
| `S` | Seite | 0-89 |
| `F` | Front | 0-149 |

- `laferrari-pass.blend`, `laferrari-tunnel.blend`: fertige Szenen, Texturen eingepackt.
- `scene.py`: baut und rendert jede Einstellung. Aufruf im Arbeitsordner:
  `SHOT=T ADT=.08 PRE=FAST MB=4 blender -b -P scene.py -- final 0 166 1 $PWD/v4/r/T 720 14`
  Bunter Look: `clay` statt `final`, Ordner `v4/k/T`, Breite `540`. Endet der Ausgabepfad auf `.blend`, wird die Szene gespeichert.
- Der Arbeitsordner (`WORK`) braucht `lf/lf.blend` (aus `../laferrari_vorbereiten.py`) und die Texturen in `tex/acg/`.
- `post4.py`: Nebel, Leuchten, Filmlook und Korn. `sound.py`: Beat, Motor, Tunnelhall. `edit.py`: Schnitt, schreibt nach `out/`.

## Quellen

"Ferrari Laferrari | www.vecarz.com" von vecarz, https://sketchfab.com/3d-models/ferrari-laferrari-wwwvecarzcom-979f7085012e4d6399f38de3f9c39012, Lizenz CC BY 4.0.
Geändert: Größe, Lackfarbe, Leuchten, Scheiben, drehbare Räder.

Texturen von ambientCG (https://ambientcg.com), Lizenz CC0: Asphalt025C, Concrete042A, Concrete044A, Rock022, Rock028.

Neue Fassung mit Schneesturm und Übergang: siehe `sturm/`.
