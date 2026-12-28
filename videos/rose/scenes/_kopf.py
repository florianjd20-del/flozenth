# Gemeinsamer Import-Kopf der Schach-Szenen
import os
import sys

_HIER = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(os.path.dirname(_HIER)))  # videos/ (rot_style)
sys.path.insert(0, os.path.dirname(_HIER))                   # videos/schach/ (figuren)

import json as _json


def dauer(name, standard):
    """Szenenlänge aus ../timing.json (von vertonen.py), sonst Standardwert."""
    p = os.path.join(os.path.dirname(_HIER), "timing.json")
    try:
        with open(p) as f:
            return float(_json.load(f)[name])
    except (OSError, KeyError, ValueError):
        return standard
