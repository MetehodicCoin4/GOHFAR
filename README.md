# GOHFAR

**GOHFAR**, short for *Global Open HF Area Reference*, aims to be an open alternative to the ITU's *CIRAF zones*. It divides the whole Earth into zones that follow the structure of the ionosphere, which shapes how shortwave propagates. The magnetic coordinate system is **quasi-dipole (QD)**, defined by Richmond (1995) and computed from [IGRF-14](https://www.ncei.noaa.gov/products/international-geomagnetic-reference-field) with [apexpy](https://github.com/aburrell/apexpy).

[DESIGN.md](DESIGN.md) explains every decision behind this project, with sources.

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="https://raw.githubusercontent.com/MetehodicCoin4/GOHFAR/main/maps/grid-patterson-dark.png">
  <img alt="World map of the 134 GOHFAR zones: 13 belts between magnetic parallels, crossed by 12 sectors" src="https://raw.githubusercontent.com/MetehodicCoin4/GOHFAR/main/maps/grid-patterson-light.png">
</picture>

*Patterson projection, which enlarges areas toward the poles.*

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="https://raw.githubusercontent.com/MetehodicCoin4/GOHFAR/main/maps/spin-ortho-dark.gif">
  <img width="440" alt="The same belts and sectors on a turning globe" src="https://raw.githubusercontent.com/MetehodicCoin4/GOHFAR/main/maps/spin-ortho-light.gif">
</picture>

*Orthographic projection, tilted 20° north and turning like Earth, with one frame centered on each half.*

## Download

Each release is one zip, `gohfar-<version>.zip`, with the zones, halves and belts as a GeoPackage, a KMZ for Google Earth, GeoJSON and Shapefiles, plus the maps at 7040 px. Its README.txt says which file opens in which program. Get it from the [latest release](https://github.com/MetehodicCoin4/GOHFAR/releases/latest).

GOHFAR is released only here. Each release page shows the zip's SHA-256, so you can check a copy you got elsewhere, and a release can't be changed once it's published.

## Glossary

- **Magnetic parallel**: a line of constant quasi-dipole magnetic latitude, measured at 300 km and named like a geographic parallel. Magnetic parallels wander across geographic latitudes, because Earth's magnetic field is tilted and uneven.
  > *Example:* the **50th magnetic parallel north** crosses the Greenwich meridian at 53.6°N, but the 90th meridian west at 40.7°N.
- **Belt**: a range of magnetic latitude bounded by magnetic parallels. The parallels at ±5°, ±25°, ±35°, ±50°, ±60° and ±74° divide the Earth into 13 belts, listed in the table below.
- **Sector**: a range of geographic longitude between two meridians, and so a range of local time. Every belt except the caps has 12 sectors, each 30° (2 hours) wide.
- **Zone**: the part of a belt within one sector. Each cap is a single zone.
- **Half**: the east or west half of a zone, split at its middle meridian. Every zone except the caps has two.
- **Cap**: the belt poleward of the 74th magnetic parallel in each hemisphere, kept whole instead of being cut into sectors.

### Belts

| Belt | Code | Magnetic latitude | Sector width | Zones | Halves |
| --- | --- | --- | --- | --- | --- |
| Equatorial | EQ | 5°S to 5°N | 30° (2 hours) | 12 | 24 |
| Crest | N1, S1 | 5° to 25° | 30° (2 hours) | 12 + 12 | 24 + 24 |
| Lower Mid-Latitude (LML) | N2, S2 | 25° to 35° | 30° (2 hours) | 12 + 12 | 24 + 24 |
| Upper Mid-Latitude (UML) | N3, S3 | 35° to 50° | 30° (2 hours) | 12 + 12 | 24 + 24 |
| Sub-Auroral | N4, S4 | 50° to 60° | 30° (2 hours) | 12 + 12 | 24 + 24 |
| Auroral | N5, S5 | 60° to 74° | 30° (2 hours) | 12 + 12 | 24 + 24 |
| Cap | N6, S6 | 74° to 90° | Whole | 1 + 1 | Whole |
| **Total** | | | | **134** | **264** + 2 caps |

Every belt except the equatorial one comes as a mirrored north and south pair, so its counts read north + south.

### Sectors

| Sector | Local mean time | Longitudes |
| --- | --- | --- |
| 01 | UTC-12 to UTC-10 | 180° to 150°W |
| 02 | UTC-10 to UTC-8 | 150°W to 120°W |
| 03 | UTC-8 to UTC-6 | 120°W to 90°W |
| 04 | UTC-6 to UTC-4 | 90°W to 60°W |
| 05 | UTC-4 to UTC-2 | 60°W to 30°W |
| 06 | UTC-2 to UTC+0 | 30°W to 0° |
| 07 | UTC+0 to UTC+2 | 0° to 30°E |
| 08 | UTC+2 to UTC+4 | 30°E to 60°E |
| 09 | UTC+4 to UTC+6 | 60°E to 90°E |
| 10 | UTC+6 to UTC+8 | 90°E to 120°E |
| 11 | UTC+8 to UTC+10 | 120°E to 150°E |
| 12 | UTC+10 to UTC+12 | 150°E to 180° |

Local mean time follows the sun, as the ionosphere does. Civil time zones follow borders instead, so they can differ from it. Each half covers one of its sector's two hours: W the first and E the second.

### Zone IDs

A zone's **ID** is its *belt's code* and its *sector's number*, joined by a hyphen.

- **Belt codes** count outward from the magnetic equator, as the table shows.
- **Sector numbers** run eastward from the 180th meridian, always with two digits, from **01** to **12**. Sector **07** starts at Greenwich.
- **Caps** have no sectors, so their IDs are just **N6** and **S6**.
- **Halves** add **W** or **E** to their zone's ID.

> [!IMPORTANT]
> N and S mean magnetic hemispheres, not geographic ones.

> *Example:* Paris is in **N3-07**. Quito, almost on the geographic equator, is in **N1-04**, because the magnetic equator passes about 11° south of it.

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="https://raw.githubusercontent.com/MetehodicCoin4/GOHFAR/main/maps/zones-patterson-dark.png">
  <img alt="World map of the 134 GOHFAR zones, each labeled with its ID" src="https://raw.githubusercontent.com/MetehodicCoin4/GOHFAR/main/maps/zones-patterson-light.png">
</picture>

*Every zone's ID, in the same projection as the map at the top.*

## Build

Needs Docker. The image is defined in the [Dockerfile](Dockerfile).

```bash
docker build -t gohfar .
```

## Run

From this folder, run the scripts in this order, since the later ones read what the earlier ones wrote:

```bash
for script in belts zones halves checks maps gohfar release; do
  docker run --rm --user "$(id -u):$(id -g)" -v "$PWD":/work gohfar python "$script.py" || break
done
```

> [!NOTE]
> `--user` makes the files it writes yours instead of root's.

## Scripts

- [`grid.py`](grid.py) holds what the scripts share: the IGRF epoch, the release version, the 300 km height, the belt table and the code that traces magnetic parallels, outlines zones and gives them IDs.
- [`belts.py`](belts.py) draws the 12 magnetic parallels that bound the belts (±5°, ±25°, ±35°, ±50°, ±60° and ±74°, epoch 2025.0) as lines in `out/belts.geojson`.
- [`zones.py`](zones.py) draws the 134 zones as polygons in `out/zones.geojson`, each with the [fields](#fields) below.
- [`halves.py`](halves.py) draws the 264 halves and the 2 caps as polygons in `out/halves.geojson`, each with the same fields plus its own ID and side.
- [`checks.py`](checks.py) tests the three files: the counts, unique IDs, full coverage without gaps or overlaps, halves that exactly fill their zones, IDs that match their fields, and one IGRF epoch and release version throughout.
- [`maps.py`](maps.py) draws the maps from the files in `out/`, so it runs after the scripts above. Each map is named for its content, projection and theme, like `grid-patterson-dark.png`. The projection part is the projection's short name in [PROJ](https://proj.org/), such as `laea` for Lambert azimuthal equal-area. Each map comes in two sizes: 1760 px wide for these docs and 7040 px wide for display elsewhere, plus a PDF of the light theme. It also draws `preview-ortho-dark.png`, the repository's 1280 by 640 px social preview, in the dark theme only; `globe-ortho`, the same globe on its own in both themes; and the turning globe above, as `spin-ortho-light.gif` and `spin-ortho-dark.gif`, 880 px wide in 24 frames. At 7040 px the dark maps get a solid background, so they display anywhere; at 1760 px they stay transparent, to blend into GitHub's dark themes.
- [`gohfar.py`](gohfar.py) converts the three GeoJSON files into the other formats: `out/gohfar.gpkg`, a GeoPackage with all three layers and their QGIS styles built in; `out/gohfar.kmz`, the same layers as folders for Google Earth; and `out/shapefile/`, with field names cut to the format's 10 characters.
- [`styles/`](styles) holds the QGIS styles for the three layers: no fill, the maps' lines, and IDs as labels.
- [`release.py`](release.py) builds `out/gohfar-<version>.zip`, the file each release carries: [`release/README.txt`](release/README.txt) with the version filled in, all four formats with the QGIS styles next to the GeoJSON and Shapefiles, and the maps at 7040 px.

Outputs go to `out/`, which git ignores: the GeoJSON, in WGS 84 longitude and latitude, the other formats, the full-size maps and the release zip. The 1760 px maps and the GIFs go to `maps/`, which git tracks, so these docs can show them.

## Fields

Every zone and half carries these fields, and its ID is also its GeoJSON `id`.

| Field | Example | Meaning |
| --- | --- | --- |
| `zone_id` | N3-07 | The zone's ID. In a half, the zone it belongs to. |
| `half_id` | N3-07W | Halves only: the half's own ID. |
| `belt_code` | N3 | The belt's code. |
| `belt_name` | Upper Mid-Latitude | The belt's name. |
| `sector_num` | 7 | The sector's number, 1 to 12, which the ID writes with two digits. Null for the caps. |
| `side` | W | Halves only: W or E. Null for the caps. |
| `qd_lat_south`, `qd_lat_north` | 35, 50 | The QD latitudes of its southern and northern edges. |
| `lon_west`, `lon_east` | 0, 30 | The longitudes of its western and eastern edges. |
| `igrf_epoch` | 2025.0 | The IGRF epoch the shapes were drawn for. |
| `release_ver` | 1.0 | The release, as text. The first number goes up when any shape changes, the second when only the fields change. |

The lines in `out/belts.geojson` carry `qd_lat`, `igrf_epoch` and `release_ver`.

## License

The code, meaning the `.py` files and the [`Dockerfile`](Dockerfile), is under the [MIT License](LICENSE). Everything else is under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/): the belts, zones and halves, these docs and any maps from this repository. You may use, share and adapt it for any purpose, as long as you credit GOHFAR, link the license and say what you changed.

> *Credit line:* From [GOHFAR](https://github.com/MetehodicCoin4/GOHFAR), [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/).

The maps take their land from [Natural Earth](https://www.naturalearthdata.com/), which is in the public domain, and set their text in [B612](https://github.com/polarsys/b612), under the SIL Open Font License 1.1. Neither is stored here: the Dockerfile downloads both into the image.