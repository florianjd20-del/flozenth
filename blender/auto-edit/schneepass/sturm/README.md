# LaFerrari im Schneesturm (60 fps, 15 s)

Bunter Blender-Look auf dem Pass (0 s), bei 3,3 s läuft eine Welle durchs Bild und macht alles echt, danach Schneesturm und Eis, bei 7,5 s Tunneleinfahrt, dann Tunnel, Seite und Front.

- `laferrari-schneesturm.blend`: Pass-Szene, Texturen eingepackt.
- `scene6.py`: Szene mit vereister Straße. `render.sh`: rendert Kameradaten, bunten Look, Tiefe und fertige Bilder.
- `sturm.py`: Flocken, Schneeschlangen, Gischt und dichter Nebel, mit der Tiefe verdeckt. `post6.py`: Filmlook.
- `edit6.py`: Welle und Schnitt. `snd6.py`: Beat, Motor, Wind.
- Tunnel, Seite und Front (`v4/r/T`, `S`, `F`) kommen aus `../scene.py`; `../post4.py` muss im Arbeitsordner liegen.

Quellen und Lizenzen: siehe `../README.md`.
