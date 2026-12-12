import json
from pathlib import Path

import numpy as np
from apexpy import Apex

EPOCH = 2025.0
HEIGHT_KM = 300
EDGES = [74, 60, 50, 35, 25, 5, -5, -25, -35, -50, -60, -74]
STEP_DEG = 0.5


def edge_points(apex, qd_lat):
    qd_lon = np.arange(0, 360 + STEP_DEG, STEP_DEG)
    lat, lon, _ = apex.qd2geo(qd_lat, qd_lon, HEIGHT_KM)
    return list(zip(lon, lat))


def split_at_antimeridian(points):
    parts = [[points[0]]]
    for (lon0, lat0), (lon1, lat1) in zip(points, points[1:]):
        if abs(lon1 - lon0) > 180:
            side = 180 if lon0 > 0 else -180
            lon1_unwrapped = lon1 + 2 * side
            lat_cross = lat0 + (lat1 - lat0) * (side - lon0) / (lon1_unwrapped - lon0)
            parts[-1].append((side, lat_cross))
            parts.append([(-side, lat_cross)])
        parts[-1].append((lon1, lat1))
    return [[[round(float(lon), 5), round(float(lat), 5)] for lon, lat in part] for part in parts]


apex = Apex(date=EPOCH)
features = [
    {
        "type": "Feature",
        "properties": {"qd_lat": qd_lat},
        "geometry": {
            "type": "MultiLineString",
            "coordinates": split_at_antimeridian(edge_points(apex, qd_lat)),
        },
    }
    for qd_lat in EDGES
]

Path("out").mkdir(exist_ok=True)
Path("out/belts.geojson").write_text(json.dumps({"type": "FeatureCollection", "features": features}))