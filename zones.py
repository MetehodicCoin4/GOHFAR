from grid import BELTS, IGRF_EPOCH, RELEASE_VER, ring, sector_num, write, zone_id

write("zones", [
    {
        "type": "Feature",
        "id": zone_id(code, west, width),
        "properties": {
            "zone_id": zone_id(code, west, width),
            "belt_code": code,
            "belt_name": name,
            "sector_num": sector_num(west, width),
            "qd_lat_south": south,
            "qd_lat_north": north,
            "lon_west": west,
            "lon_east": west + width,
            "igrf_epoch": IGRF_EPOCH,
            "release_ver": RELEASE_VER,
        },
        "geometry": {"type": "Polygon", "coordinates": [ring(south, north, west, west + width)]},
    }
    for code, name, south, north, width in BELTS
    for west in range(-180, 180, width)
])