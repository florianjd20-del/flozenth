# Auto-Edit BMW M3 (Blender 5.3)

Hochkant-Video 9:16, 24 fps, 31 s: Viewport-Look, dann fertiger Render auf nasser Straße.

- `auto-edit.blend`: fertige Szene, Texturen sind eingepackt. Kamera, Auto und Verkehr sind animiert (Bilder 0-635).
- `scene.py`: baut die ganze Szene per Skript. Aufruf: `blender -b -P scene.py -- final 156 636 1 AUSGABEORDNER 540 12` (`clay` statt `final` ergibt den bunten Viewport-Look). Die Umgebungsvariable `M3` gibt den Pfad zum vorbereiteten Automodell an.
- `m3_vorbereiten_1.py`, `m3_vorbereiten_2.py`: trennen die Räder ab, reparieren die Scheiben und machen die Rücklichter leuchtend.
- `sound.py`: eigener Beat plus Motorgeräusch.
- `edit.py`: fertiger Schnitt auf den Beat (Übergänge, Zooms, Farblook, Ton). Erwartet die Bildordner `clay`, `final`, `c1`, `c2`, `c3` neben sich.

Nahaufnahmen: `CLOSE=1` (Felge, Bilder 300-345), `CLOSE=2` (Scheinwerfer, 420-465), `CLOSE=3` (Rücklicht, 560-605) vor den Aufruf von `scene.py` setzen.

## Quellen

"2021 BMW M3 Competition" von supercarmodels, https://sketchfab.com/3d-models/2021-bmw-m3-competition-a9027a26b7ee4da4b564d939b6c27559, Lizenz CC BY 4.0.
Geändert: Lackfarbe, Leuchten, Scheiben, Kennzeichen, drehbare Räder.
