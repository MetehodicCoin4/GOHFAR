from grid import BELTS, ring, write, zone_id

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