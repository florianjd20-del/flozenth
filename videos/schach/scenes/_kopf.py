# Gemeinsamer Import-Kopf der Schach-Szenen
import os
import sys

_HIER = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(os.path.dirname(_HIER)))  # videos/ (rot_style)
sys.path.insert(0, os.path.dirname(_HIER))                   # videos/schach/ (figuren)
