import numpy as np

from grid import BELTS, EDGES, parallel, write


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


write("zones", [
    {
        "type": "Feature",
        "id": zone_id(code, west, width),
        "properties": {
            "belt": name,
            "qd_lat_south": south,
            "qd_lat_north": north,
            "lon_west": west,
            "lon_east": west + width,
        },
        "geometry": {"type": "Polygon", "coordinates": [ring(south, north, west, west + width)]},
    }
    for code, name, south, north, width in BELTS
    for west in range(-180, 180, width)
])