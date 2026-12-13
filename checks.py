import json
from collections import Counter
from pathlib import Path


def load(name):
    return json.loads(Path(f"out/{name}.geojson").read_text())["features"]


def edges(feature):
    ring = [tuple(point) for point in feature["geometry"]["coordinates"][0]]
    return list(zip(ring, ring[1:]))


def area(feature):
    return sum(a[0] * b[1] - b[0] * a[1] for a, b in edges(feature)) / 2


def on_border(edge):
    (lon_a, lat_a), (lon_b, lat_b) = edge
    return (lon_a == lon_b and abs(lon_a) == 180) or (lat_a == lat_b and abs(lat_a) == 90)


def rebuilt(properties):
    code, sector = properties["belt_code"], properties["sector_num"]
    zone = code if sector is None else f"{code}-{sector:02d}"
    return zone, zone + (properties.get("side") or "")


def check(name, count):
    features = load(name)
    ids = {feature["id"] for feature in features}
    assert len(features) == count, f"{name}: {len(features)} features instead of {count}"
    assert len(ids) == count, f"{name}: duplicate IDs"
    assert all(area(feature) > 0 for feature in features), f"{name}: a polygon runs clockwise"
    counts = Counter(edge for feature in features for edge in edges(feature))
    assert max(counts.values()) == 1, f"{name}: two polygons overlap along an edge"
    lone = [edge for edge in counts if edge[::-1] not in counts and not on_border(edge)]
    assert not lone, f"{name}: {len(lone)} edges have no twin"
    total = sum(area(feature) for feature in features)
    assert abs(total - 360 * 180) < 1e-6, f"{name}: covers {total} square degrees instead of 64800"
    print(f"{name}: {count} polygons, no gaps or overlaps")
    return features


zones = check("zones", 134)
halves = check("halves", 266)

for zone in zones:
    own = [half for half in halves if half["properties"]["zone_id"] == zone["id"]]
    names = {half["id"] for half in own}
    assert names in ({zone["id"] + "W", zone["id"] + "E"}, {zone["id"]}), f"{zone['id']}: halves named {names}"
    parts = {edge for half in own for edge in edges(half)}
    outline = {edge for edge in parts if edge[::-1] not in parts}
    assert outline == set(edges(zone)), f"{zone['id']} differs from its halves"
print("every zone matches its halves")

for key, features in (("zone_id", zones), ("half_id", halves)):
    for feature in features:
        zone_id, full_id = rebuilt(feature["properties"])
        assert feature["id"] == feature["properties"][key] == full_id, f"{feature['id']}: ID and fields differ"
        assert feature["properties"]["zone_id"] == zone_id, f"{feature['id']}: wrong zone_id"
print("every ID matches its fields")

stamps = {
    (feature["properties"]["igrf_epoch"], feature["properties"]["release_ver"])
    for name in ("zones", "halves", "belts")
    for feature in load(name)
}
assert len(stamps) == 1, f"the files mix epochs or release versions: {stamps}"
igrf_epoch, release_ver = stamps.pop()
print(f"every file is igrf_epoch {igrf_epoch}, release_ver {release_ver}")