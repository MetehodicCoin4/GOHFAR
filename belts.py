from grid import EDGES, IGRF_EPOCH, RELEASE_VER, parallel, write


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


write("belts", [
    {
        "type": "Feature",
        "properties": {"qd_lat": qd_lat, "igrf_epoch": IGRF_EPOCH, "release_ver": RELEASE_VER},
        "geometry": {
            "type": "MultiLineString",
            "coordinates": split_at_antimeridian(list(zip(*parallel(qd_lat)))),
        },
    }
    for qd_lat in EDGES
])