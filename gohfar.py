from pathlib import Path

import fiona

GPKG = Path("out/gohfar.gpkg")
STYLES = {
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

GPKG.unlink(missing_ok=True)
for name in ("zones", "halves", "belts"):
    with fiona.open(f"out/{name}.geojson") as src:
        schema = src.schema
        schema["properties"].pop("id", None)
        fields = schema["properties"]
        with fiona.open(GPKG, "w", driver="GPKG", layer=name, schema=schema, crs=src.crs) as dst:
            for f in src:
                dst.write({"geometry": f.geometry, "properties": {k: f.properties[k] for k in fields}})

with fiona.open(GPKG, "w", driver="GPKG", layer="layer_styles", schema=STYLES, FID="id") as dst:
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