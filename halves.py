from grid import BELTS, ring, write, zone_id


def split(west, width):
    if width == 360:
        return [("", west, west + width)]
    middle = west + width // 2
    return [("W", west, middle), ("E", middle, west + width)]


write("halves", [
    {
        "type": "Feature",
        "id": zone_id(code, west, width) + side,
        "properties": {
            "zone": zone_id(code, west, width),
            "belt": name,
            "qd_lat_south": south,
            "qd_lat_north": north,
            "lon_west": half_west,
            "lon_east": half_east,
        },
        "geometry": {"type": "Polygon", "coordinates": [ring(south, north, half_west, half_east)]},
    }
    for code, name, south, north, width in BELTS
    for west in range(-180, 180, width)
    for side, half_west, half_east in split(west, width)
])