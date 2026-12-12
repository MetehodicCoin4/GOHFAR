# GOHFAR

**GOHFAR**, short for *Global Open HF Area Reference*, aims to be an open alternative to the ITU's *CIRAF zones*. It divides the whole Earth into zones that follow the structure of the ionosphere, which governs how shortwave propagates. The magnetic coordinate system is **quasi-dipole** (Richmond, 1995), computed from [IGRF-14](https://www.ncei.noaa.gov/products/international-geomagnetic-reference-field) with [apexpy](https://github.com/aburrell/apexpy).

## Glossary

- **Magnetic parallel**: a line of constant quasi-dipole magnetic latitude, measured at 300 km and named like a geographic parallel. Magnetic parallels wander across geographic latitudes, because Earth's magnetic field is tilted and uneven.
  > *Example:* the **50th magnetic parallel north** crosses the Greenwich meridian at 53.6°N, but the 90th meridian west at 40.7°N.
- **Belt**: a range of magnetic latitude bounded by magnetic parallels. The parallels at ±5°, ±25°, ±35°, ±50°, ±60° and ±74° divide the Earth into 13 belts, listed in the table below.
- **Sector**: a range of geographic longitude between two meridians, and so a range of local time. Its width depends on the belt, as the table shows.
- **Zone**: the part of a belt within one sector. Each cap is a single zone.
- **Half**: the east or west half of a zone, split at its middle meridian. Every zone except the caps has two.
- **Cap**: the belt poleward of the 74th magnetic parallel in each hemisphere, kept whole instead of being cut into sectors.

### Belts

| Belt | Magnetic latitude | Sector width | Zones | Halves |
| --- | --- | --- | --- | --- |
| Equatorial | 5°S to 5°N | 30° (2 hours) | 12 | 24 |
| Crest | 5° to 25° | 30° (2 hours) | 12 + 12 | 24 + 24 |
| Lower mid-latitude | 25° to 35° | 30° (2 hours) | 12 + 12 | 24 + 24 |
| Upper mid-latitude | 35° to 50° | 30° (2 hours) | 12 + 12 | 24 + 24 |
| Sub-auroral | 50° to 60° | 60° (4 hours) | 6 + 6 | 12 + 12 |
| Auroral | 60° to 74° | 60° (4 hours) | 6 + 6 | 12 + 12 |
| Cap | 74° to 90° | Whole | 1 + 1 | Whole |
| **Total** | | | **110** | **216** + 2 caps |

Every belt except the equatorial one comes as a mirrored north and south pair, so its counts read north + south.

## Build

Needs Docker. The image is defined in the [Dockerfile](Dockerfile).

```bash
docker build -t gohfar .
```

## Run

From this folder:

```bash
docker run --rm --user "$(id -u):$(id -g)" -v "$PWD":/work gohfar python belts.py
```

> [!NOTE]
> `--user` makes the files it writes yours instead of root's.

## Scripts

- [`grid.py`](grid.py) holds what the scripts share: the epoch, the 300km height, the belt table and the code that traces a magnetic parallel.
- [`belts.py`](belts.py) draws the 12 magnetic parallels that bound the belts (±5°, ±25°, ±35°, ±50°, ±60° and ±74°, epoch 2025) as lines in `out/belts.geojson`.
- [`zones.py`](zones.py) draws the 110 zones as polygons in `out/zones.geojson`, with each zone's belt, hemisphere and edges as properties.

Outputs go to `out/`, which git ignores, as GeoJSON in WGS 84 longitude and latitude.