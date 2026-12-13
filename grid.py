import json
from pathlib import Path

import numpy as np
from apexpy import Apex

IGRF_EPOCH = 2025.0
RELEASE_VER = "1.0"
HEIGHT_KM = 300
STEP_DEG = 0.5
BELTS = [
    ("S6", "Cap", -90, -74, 360),
    ("S5", "Auroral", -74, -60, 30),
    ("S4", "Sub-Auroral", -60, -50, 30),
    ("S3", "Upper Mid-Latitude", -50, -35, 30),
    ("S2", "Lower Mid-Latitude", -35, -25, 30),
    ("S1", "Crest", -25, -5, 30),
    ("EQ", "Equatorial", -5, 5, 30),
    ("N1", "Crest", 5, 25, 30),
    ("N2", "Lower Mid-Latitude", 25, 35, 30),
    ("N3", "Upper Mid-Latitude", 35, 50, 30),
    ("N4", "Sub-Auroral", 50, 60, 30),
    ("N5", "Auroral", 60, 74, 30),
    ("N6", "Cap", 74, 90, 360),
]
EDGES = sorted({lat for _, _, south, north, _ in BELTS for lat in (south, north)} - {-90, 90}, reverse=True)

apex = Apex(date=IGRF_EPOCH)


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
    points = np.union1d(lon[inside], np.arange(west, east + 1, 15))
    return list(zip(points, np.interp(points, lon, lat, period=360)))


def ring(south, north, west, east):
    lower = boundary(south, west, east)
    upper = boundary(north, west, east)[::-1]
    return [[round(float(lon), 5), round(float(lat), 5)] for lon, lat in lower + upper + lower[:1]]


def sector_num(west, width):
    if width == 360:
        return None
    return (west + 180) // width + 1


def zone_id(code, west, width):
    if width == 360:
        return code
    return f"{code}-{sector_num(west, width):02d}"


def write(name, features):
    Path("out").mkdir(exist_ok=True)
    Path(f"out/{name}.geojson").write_text(json.dumps({"type": "FeatureCollection", "features": features}))