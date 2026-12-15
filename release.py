import json
import shutil
import zipfile
from pathlib import Path

LAYERS = ("zones", "halves", "belts")
MAPS = (
    "grid-patterson", "zones-patterson", "halves-patterson",
    "caps-laea", "n6-laea", "s6-laea", "sizes-eqearth",
)

version = json.loads(Path("out/zones.geojson").read_text())["features"][0]["properties"]["release_ver"]
top = f"gohfar-{version}"
sources = {"gohfar.gpkg": "out/gohfar.gpkg", "gohfar.kmz": "out/gohfar.kmz"}
for layer in LAYERS:
    sources[f"geojson/{layer}.geojson"] = f"out/{layer}.geojson"
    sources[f"geojson/{layer}.qml"] = f"styles/{layer}.qml"
    sources[f"shapefile/{layer}.qml"] = f"styles/{layer}.qml"
    for ext in ("shp", "shx", "dbf", "prj", "cpg"):
        sources[f"shapefile/{layer}.{ext}"] = f"out/shapefile/{layer}.{ext}"
for name in MAPS:
    for file in (f"{name}-light.png", f"{name}-dark.png", f"{name}-light.pdf"):
        sources[f"maps/{file}"] = f"out/maps/{file}"

missing = [path for path in sources.values() if not Path(path).exists()]
if missing:
    raise SystemExit("Missing, so run the other scripts first:\n" + "\n".join(missing))

contents = {name: Path(path).read_bytes() for name, path in sources.items()}
contents["README.txt"] = Path("release/README.txt").read_text().replace("{version}", version).encode()

folder = Path("out") / top
shutil.rmtree(folder, ignore_errors=True)
with zipfile.ZipFile(f"out/{top}.zip", "w") as z:
    for name in sorted(contents):
        path = folder / name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(contents[name])
        info = zipfile.ZipInfo(f"{top}/{name}")
        info.external_attr = 0o644 << 16
        z.writestr(info, contents[name], zipfile.ZIP_DEFLATED)