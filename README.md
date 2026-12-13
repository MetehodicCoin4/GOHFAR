# GOHFAR

**GOHFAR**, short for *Global Open HF Area Reference*, aims to be an open alternative to the ITU's *CIRAF zones*. It divides the whole Earth into zones that follow the structure of the ionosphere, which shapes how shortwave propagates. The magnetic coordinate system is **quasi-dipole (QD)**, defined by Richmond (1995) and computed from [IGRF-14](https://www.ncei.noaa.gov/products/international-geomagnetic-reference-field) with [apexpy](https://github.com/aburrell/apexpy).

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
| Lower mid-latitude | N2, S2 | 25° to 35° | 30° (2 hours) | 12 + 12 | 24 + 24 |
| Upper mid-latitude | N3, S3 | 35° to 50° | 30° (2 hours) | 12 + 12 | 24 + 24 |
| Sub-auroral | N4, S4 | 50° to 60° | 30° (2 hours) | 12 + 12 | 24 + 24 |
| Auroral | N5, S5 | 60° to 74° | 30° (2 hours) | 12 + 12 | 24 + 24 |
| Cap | N6, S6 | 74° to 90° | Whole | 1 + 1 | Whole |
| **Total** | | | | **134** | **264** + 2 caps |

Every belt except the equatorial one comes as a mirrored north and south pair, so its counts read north + south.

### Zone IDs

A zone's **ID** is its *belt's code* and its *sector's number*, joined by a hyphen.

- **Belt codes** count outward from the magnetic equator, as the table shows.
- **Sector numbers** run eastward from the 180th meridian, always with two digits, from **01** to **12**. Sector **07** starts at Greenwich.
- **Caps** have no sectors, so their IDs are just **N6** and **S6**.
- **Halves** add **W** or **E** to their zone's ID.

> [!IMPORTANT]
> N and S mean magnetic hemispheres, not geographic ones.

> *Example:* Paris is in **N3-07**. Quito, almost on the geographic equator, is in **N1-04**, because the magnetic equator passes about 11° south of it.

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

- [`grid.py`](grid.py) holds what the scripts share: the epoch, the 300 km height, the belt table and the code that traces magnetic parallels, outlines zones and gives them IDs.
- [`belts.py`](belts.py) draws the 12 magnetic parallels that bound the belts (±5°, ±25°, ±35°, ±50°, ±60° and ±74°, epoch 2025) as lines in `out/belts.geojson`.
- [`zones.py`](zones.py) draws the 134 zones as polygons in `out/zones.geojson`, each with its ID, belt and edges.
- [`halves.py`](halves.py) draws the 264 halves and the 2 caps as polygons in `out/halves.geojson`, each with its ID, zone, belt and edges.
- [`checks.py`](checks.py) tests the files from `zones.py` and `halves.py`: the counts, unique IDs, full coverage without gaps or overlaps, and halves that exactly fill their zones.

Outputs go to `out/`, which git ignores, as GeoJSON in WGS 84 longitude and latitude.