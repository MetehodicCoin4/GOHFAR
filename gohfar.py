import json
import zipfile
from pathlib import Path
from xml.sax.saxutils import escape

import fiona
import numpy as np
from shapely.geometry import LineString, shape
from shapely.ops import polylabel

GPKG = Path("out/gohfar.gpkg")
KMZ = Path("out/gohfar.kmz")
SHAPEFILE = Path("out/shapefile")
REPO = "https://github.com/MetehodicCoin4/GOHFAR"
STYLE_TABLE = {
    "geometry": "None",
    "properties": {
        "f_table_catalog": "str:256",
        "f_table_schema": "str:256",
        "f_table_name": "str:256",
        "f_geometry_column": "str:256",
        "styleName": "str:30",
        "styleQML": "str",
        "styleSLD": "str",
        "useAsDefault": "bool",
        "description": "str",
        "owner": "str:30",
        "ui": "str:30",
        "update_time": "datetime",
    },
}
FRAME = LineString([(-180, -90), (-180, 90), (180, 90), (180, -90), (-180, -90)])
LIGHT = "ffe6e6e6"
DIM = "ff8a8a8a"


def features(name):
    return json.loads(Path(f"out/{name}.geojson").read_text())["features"]


def coordinates(line):
    return " ".join(f"{x},{y}" for x, y in line.coords)


def lines(geometry):
    return "".join(
        f"<LineString><tessellate>1</tessellate><coordinates>{coordinates(part)}</coordinates></LineString>"
        for part in getattr(geometry, "geoms", [geometry])
    )


def split_meridian(p):
    x = p["lon_east"] if p["side"] == "W" else p["lon_west"]
    return LineString([(x, -90), (x, 90)])


def cut(p):
    if p["sector_num"] is None:
        return FRAME
    return split_meridian(p) if "side" in p else LineString()


def label_point(polygon, edges, cap):
    if cap:
        lon, lat = np.radians(edges.coords).T
        x, y, z = (np.cos(lat) * np.cos(lon)).sum(), (np.cos(lat) * np.sin(lon)).sum(), np.sin(lat).sum()
        return np.degrees(np.arctan2(y, x)), np.degrees(np.arctan2(z, np.hypot(x, y)))
    point = polylabel(polygon, 0.01)
    return point.x, point.y


def style(name, color, width, label_scale=0):
    line = f"<LineStyle><color>{color}</color><width>{width}</width></LineStyle>"
    if not label_scale:
        return f'<Style id="{name}">{line}</Style>'
    icon = "<IconStyle><scale>0</scale></IconStyle>"
    text = f"<LabelStyle><color>{LIGHT}</color><scale>{label_scale}</scale></LabelStyle>"
    fill = "<PolyStyle><color>01000000</color><outline>0</outline></PolyStyle>"
    return f'<Style id="{name}">{icon}{text}{line}{fill}</Style>'


def placemark(p, name, style_id, geometry, hidden):
    data = "".join(
        f'<Data name="{k}"><value>{escape(str(v))}</value></Data>' for k, v in p.items() if v is not None
    )
    visibility = "<visibility>0</visibility>" if hidden else ""
    return (
        f"<Placemark><name>{escape(name)}</name>{visibility}<styleUrl>#{style_id}</styleUrl>"
        f"<ExtendedData>{data}</ExtendedData>{geometry}</Placemark>"
    )


def area(f, style_id, hidden=False):
    p, polygon = f["properties"], shape(f["geometry"])
    edges = polygon.boundary.difference(cut(p))
    x, y = label_point(polygon, edges, p["sector_num"] is None)
    ring = coordinates(polygon.exterior)
    geometry = (
        f"<MultiGeometry><Point><coordinates>{round(float(x), 5)},{round(float(y), 5)}</coordinates></Point>"
        f"<Polygon><outerBoundaryIs><LinearRing><tessellate>1</tessellate><coordinates>{ring}</coordinates>"
        f"</LinearRing></outerBoundaryIs></Polygon>{lines(edges)}</MultiGeometry>"
    )
    return placemark(p, p.get("half_id", p["zone_id"]), style_id, geometry, hidden)


def split(f):
    p = f["properties"]
    line = shape(f["geometry"]).boundary.intersection(split_meridian(p))
    geometry = f"<MultiGeometry>{lines(line)}</MultiGeometry>"
    return placemark({"zone_id": p["zone_id"]}, p["zone_id"], "split", geometry, True)


def belt(f):
    p = f["properties"]
    name = f"QD {abs(p['qd_lat']):g}\N{DEGREE SIGN} {'N' if p['qd_lat'] > 0 else 'S'}"
    return placemark(p, name, "belt", f"<MultiGeometry>{lines(shape(f['geometry']))}</MultiGeometry>", False)


def folder(name, items, hidden=False):
    visibility = "<visibility>0</visibility>" if hidden else ""
    return f"<Folder><name>{name}</name>{visibility}\n" + "\n".join(items) + "\n</Folder>"


GPKG.unlink(missing_ok=True)
SHAPEFILE.mkdir(exist_ok=True)
for name in ("zones", "halves", "belts"):
    with fiona.open(f"out/{name}.geojson") as src:
        fields = {k: v for k, v in src.schema["properties"].items() if k != "id"}
        full = {"geometry": src.schema["geometry"], "properties": fields}
        short = {"geometry": src.schema["geometry"], "properties": {k[:10]: v for k, v in fields.items()}}
        with (
            fiona.open(GPKG, "w", driver="GPKG", layer=name, schema=full, crs=src.crs) as gpkg,
            fiona.open(SHAPEFILE / f"{name}.shp", "w", schema=short, crs=src.crs, encoding="utf-8") as shp,
        ):
            for f in src:
                values = {k: f.properties[k] for k in fields}
                gpkg.write({"geometry": f.geometry, "properties": values})
                shp.write({"geometry": f.geometry, "properties": {k[:10]: v for k, v in values.items()}})

with fiona.open(GPKG, "w", driver="GPKG", layer="layer_styles", schema=STYLE_TABLE, FID="id") as dst:
    for name in ("zones", "halves", "belts"):
        dst.write({"geometry": None, "properties": {
            "f_table_catalog": "",
            "f_table_schema": "",
            "f_table_name": name,
            "f_geometry_column": "geom",
            "styleName": "GOHFAR",
            "styleQML": Path(f"styles/{name}.qml").read_text(),
            "styleSLD": "",
            "useAsDefault": True,
            "description": "",
            "owner": "",
            "ui": None,
            "update_time": None,
        }})

zones, halves, belts = (features(name) for name in ("zones", "halves", "belts"))
release = zones[0]["properties"]["release_ver"]
splits = folder("Splits", [split(f) for f in halves if f["properties"]["side"] == "W"], True)
kml = "\n".join([
    '<?xml version="1.0" encoding="UTF-8"?>',
    '<kml xmlns="http://www.opengis.net/kml/2.2"><Document>',
    f"<name>GOHFAR {release}</name>",
    f"<description>Global Open HF Area Reference, release {release}. CC BY 4.0. {REPO}</description>",
    style("zone", LIGHT, 1.5, 0.8) + style("half", LIGHT, 1.5, 0.7),
    style("split", DIM, 1.5) + style("belt", LIGHT, 3),
    folder("Zones", [area(f, "zone") for f in zones]),
    folder("Halves", [area(f, "half", True) for f in halves] + [splits], True),
    folder("Belts", [belt(f) for f in belts]),
    "</Document></kml>",
])
with zipfile.ZipFile(KMZ, "w") as z:
    z.writestr(zipfile.ZipInfo("doc.kml"), kml, zipfile.ZIP_DEFLATED)