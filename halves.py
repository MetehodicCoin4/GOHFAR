from grid import BELTS, IGRF_EPOCH, RELEASE_VER, ring, sector_num, write, zone_id


def split(west, width):
    if width == 360:
        return [(None, west, west + width)]
    middle = west + width // 2
    return [("W", west, middle), ("E", middle, west + width)]


write("halves", [
    {
        "type": "Feature",
        "id": zone_id(code, west, width) + (side or ""),
        "properties": {
            "half_id": zone_id(code, west, width) + (side or ""),
            "zone_id": zone_id(code, west, width),
            "belt_code": code,
            "belt_name": name,
            "sector_num": sector_num(west, width),
            "side": side,
            "qd_lat_south": south,
            "qd_lat_north": north,
            "lon_west": half_west,
            "lon_east": half_east,
            "igrf_epoch": IGRF_EPOCH,
            "release_ver": RELEASE_VER,
        },
        "geometry": {"type": "Polygon", "coordinates": [ring(south, north, half_west, half_east)]},
    }
    for code, name, south, north, width in BELTS
    for west in range(-180, 180, width)
    for side, half_west, half_east in split(west, width)
])