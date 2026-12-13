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


zones = check("zones", 110)
halves = check("halves", 218)

for zone in zones:
    own = [half for half in halves if half["properties"]["zone"] == zone["id"]]
    names = {half["id"] for half in own}
    assert names in ({zone["id"] + "W", zone["id"] + "E"}, {zone["id"]}), f"{zone['id']}: halves named {names}"
    parts = {edge for half in own for edge in edges(half)}
    outline = {edge for edge in parts if edge[::-1] not in parts}
    assert outline == set(edges(zone)), f"{zone['id']} differs from its halves"
print("every zone matches its halves")