# Auto-Edit (Blender 5.3)

Hochkant-Video 9:16, 24 fps, 26,5 s: Viewport-Look, dann fertiger Render auf nasser Straße.

- `auto-edit.blend`: fertige Szene, Texturen sind eingepackt. Kamera, Auto und Verkehr sind animiert (Bilder 0-635).
- `scene.py`: baut die ganze Szene per Skript. Aufruf: `blender -b -P scene.py -- final 156 636 1 AUSGABEORDNER 540 12` (`clay` statt `final` ergibt den bunten Viewport-Look). Der Pfad zum Automodell steht oben in `CAR`.
- `sound.py`: eigener Beat plus Motorgeräusch.
- `schnitt.sh`: Übergang, Farblook und Ton mit ffmpeg. Die Pfade darin sind die der Bau-Umgebung.

Schnitte: Bild 156 (Übergang zum Render), 276 (Frontansicht), 492 (Heck).

## Quellen

Automodell "Car Concept" aus KhronosGroup/glTF-Sample-Assets, Lizenz CC BY 4.0, auf Basis eines CC0-Modells von Unity Fan.
Geändert: schwarze Lackierung, Heckflügel, Frontlippe, Innenraum und Kennzeichen ausgeblendet.
