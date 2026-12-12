import json
from pathlib import Path

import numpy as np
from apexpy import Apex

EPOCH = 2025.0
HEIGHT_KM = 300
STEP_DEG = 0.5
BELTS = [
    ("cap", "S", -90, -74, 360),
    ("auroral", "S", -74, -60, 60),
    ("sub-auroral", "S", -60, -50, 60),
    ("upper mid-latitude", "S", -50, -35, 30),
    ("lower mid-latitude", "S", -35, -25, 30),
    ("crest", "S", -25, -5, 30),
    ("equatorial", None, -5, 5, 30),
    ("crest", "N", 5, 25, 30),
    ("lower mid-latitude", "N", 25, 35, 30),
    ("upper mid-latitude", "N", 35, 50, 30),
    ("sub-auroral", "N", 50, 60, 60),
    ("auroral", "N", 60, 74, 60),
    ("cap", "N", 74, 90, 360),
]
EDGES = sorted({lat for _, _, south, north, _ in BELTS for lat in (south, north)} - {-90, 90}, reverse=True)

apex = Apex(date=EPOCH)


def parallel(qd_lat):
    qd_lon = np.arange(0, 360 + STEP_DEG, STEP_DEG)
    lat, lon, _ = apex.qd2geo(qd_lat, qd_lon, HEIGHT_KM)
    return lon, lat


def write(name, features):
    Path("out").mkdir(exist_ok=True)
    Path(f"out/{name}.geojson").write_text(json.dumps({"type": "FeatureCollection", "features": features}))