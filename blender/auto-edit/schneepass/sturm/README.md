# LaFerrari im Schneesturm (60 fps, 15 s)

Bunter Blender-Look auf dem Pass (0 s), bei 3,3 s läuft eine Welle durchs Bild und macht alles echt, danach Schneesturm und Eis, bei 7,5 s Tunneleinfahrt, dann Tunnel, Seite und Front.

- `laferrari-schneesturm.blend`: Pass-Szene, Texturen eingepackt.
- `scene6.py`: Szene mit vereister Straße. `render.sh`: rendert Kameradaten, bunten Look, Tiefe und fertige Bilder.
- `sturm.py`: Flocken, Schneeschlangen, Gischt und dichter Nebel, mit der Tiefe verdeckt. `post6.py`: Filmlook.
- `edit6.py`: Welle und Schnitt. `snd6.py`: Beat, Motor, Wind.
- Tunnel, Seite und Front (`v4/r/T`, `S`, `F`) kommen aus `../scene.py`; `../post4.py` muss im Arbeitsordner liegen.

Quellen und Lizenzen: siehe `../README.md`.

## Lange Fassung (26 s)

Sechs neue Einstellungen aus `scene7.py`: `V` Front im Sturm, `N` Hinterrad, `H` von oben, `X` Kamerafahrt im Tunnel, `A` Tunnelausfahrt und Ende, `G` Tunneleinfahrt mit der Kamera hinter dem Auto (ersetzt `E` und `T`).
`render_lang.sh` rendert sie, `snd7.py` macht den Ton, `edit7.py` schneidet. `edit7.py` und `edit6.py` nutzen dieselben `sturm.py` und `post6.py`.
`laferrari-tunnelausfahrt.blend`: Szene `A`, Texturen eingepackt.

Beim Drop schneidet `edit7.py` direkt vom Blender-Look zum fertigen Film. Mit `WELLE=1` kommt die alte Welle zurück.

Schnee-Physik in `sturm.py`: Fahrtwind = Tempo der Szene (58 m/s), Seitenwind überall aus derselben Richtung, Gischt wird von der Luft gebremst, im Tunnel kein Schneefall. Gilt auch für `edit6.py`.
