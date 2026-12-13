import json
from pathlib import Path

import numpy as np
from apexpy import Apex

EPOCH = 2025.0
HEIGHT_KM = 300
STEP_DEG = 0.5
BELTS = [
    ("S6", "cap", -90, -74, 360),
    ("S5", "auroral", -74, -60, 60),
    ("S4", "sub-auroral", -60, -50, 60),
    ("S3", "upper mid-latitude", -50, -35, 30),
    ("S2", "lower mid-latitude", -35, -25, 30),
    ("S1", "crest", -25, -5, 30),
    ("EQ", "equatorial", -5, 5, 30),
    ("N1", "crest", 5, 25, 30),
    ("N2", "lower mid-latitude", 25, 35, 30),
    ("N3", "upper mid-latitude", 35, 50, 30),
    ("N4", "sub-auroral", 50, 60, 60),
    ("N5", "auroral", 60, 74, 60),
    ("N6", "cap", 74, 90, 360),
]
EDGES = sorted({lat for _, _, south, north, _ in BELTS for lat in (south, north)} - {-90, 90}, reverse=True)

apex = Apex(date=EPOCH)


def parallel(qd_lat):
    qd_lon = np.arange(0, 360 + STEP_DEG, STEP_DEG)
    lat, lon, _ = apex.qd2geo(qd_lat, qd_lon, HEIGHT_KM)
    return lon, lat


def track(qd_lat):
    lon, lat = parallel(qd_lat)
    order = np.argsort(lon[:-1])
    return lon[order], lat[order]


tracks = {qd_lat: track(qd_lat) for qd_lat in EDGES}


def boundary(qd_lat, west, east):
    if abs(qd_lat) == 90:
        return [(west, qd_lat), (east, qd_lat)]
    lon, lat = tracks[qd_lat]
    inside = (lon > west) & (lon < east)
    return [
        (west, np.interp(west, lon, lat, period=360)),
        *zip(lon[inside], lat[inside]),
        (east, np.interp(east, lon, lat, period=360)),
    ]


def ring(south, north, west, east):
    lower = boundary(south, west, east)
    upper = boundary(north, west, east)[::-1]
    return [[round(float(lon), 5), round(float(lat), 5)] for lon, lat in lower + upper + lower[:1]]


def zone_id(code, west, width):
    if width == 360:
        return code
    return f"{code}-{(west + 180) // width + 1:02d}"


def write(name, features):
    Path("out").mkdir(exist_ok=True)
    Path(f"out/{name}.geojson").write_text(json.dumps({"type": "FeatureCollection", "features": features}))