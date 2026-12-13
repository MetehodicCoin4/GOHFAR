# GOHFAR

**GOHFAR**, short for *Global Open HF Area Reference*, aims to be an open alternative to the ITU's *CIRAF zones*. It divides the whole Earth into zones that follow the structure of the ionosphere, which shapes how shortwave propagates. The magnetic coordinate system is **quasi-dipole (QD)**, defined by Richmond (1995) and computed from [IGRF-14](https://www.ncei.noaa.gov/products/international-geomagnetic-reference-field) with [apexpy](https://github.com/aburrell/apexpy).

## Glossary

- **Magnetic parallel**: a line of constant quasi-dipole magnetic latitude, measured at 300 km and named like a geographic parallel. Magnetic parallels wander across geographic latitudes, because Earth's magnetic field is tilted and uneven.
  > *Example:* the **50th magnetic parallel north** crosses the Greenwich meridian at 53.6\u00b0N, but the 90th meridian west at 40.7\u00b0N.
- **Belt**: a range of magnetic latitude bounded by magnetic parallels. The parallels at \u00b15\u00b0, \u00b125\u00b0, \u00b135\u00b0, \u00b150\u00b0, \u00b160\u00b0 and \u00b174\u00b0 divide the Earth into 13 belts, listed in the table below.
- **Sector**: a range of geographic longitude between two meridians, and so a range of local time. Its width depends on the belt, as the table shows.
- **Zone**: the part of a belt within one sector. Each cap is a single zone.
- **Half**: the east or west half of a zone, split at its middle meridian. Every zone except the caps has two.
- **Cap**: the belt poleward of the 74th magnetic parallel in each hemisphere, kept whole instead of being cut into sectors.

### Belts

| Belt | Code | Magnetic latitude | Sector width | Zones | Halves |
| --- | --- | --- | --- | --- | --- |
| Equatorial | EQ | 5\u00b0S to 5\u00b0N | 30\u00b0 (2 hours) | 12 | 24 |
| Crest | N1, S1 | 5\u00b0 to 25\u00b0 | 30\u00b0 (2 hours) | 12 + 12 | 24 + 24 |
| Lower mid-latitude | N2, S2 | 25\u00b0 to 35\u00b0 | 30\u00b0 (2 hours) | 12 + 12 | 24 + 24 |
| Upper mid-latitude | N3, S3 | 35\u00b0 to 50\u00b0 | 30\u00b0 (2 hours) | 12 + 12 | 24 + 24 |
| Sub-auroral | N4, S4 | 50\u00b0 to 60\u00b0 | 60\u00b0 (4 hours) | 6 + 6 | 12 + 12 |
| Auroral | N5, S5 | 60\u00b0 to 74\u00b0 | 60\u00b0 (4 hours) | 6 + 6 | 12 + 12 |
| Cap | N6, S6 | 74\u00b0 to 90\u00b0 | Whole | 1 + 1 | Whole |
| **Total** | | | | **110** | **216** + 2 caps |

Every belt except the equatorial one comes as a mirrored north and south pair, so its counts read north + south.

### Zone IDs

A zone's **ID** is its *belt's code* and its *sector's number*, joined by a hyphen.

- **Belt codes** count outward from the magnetic equator, as the table shows.
- **Sector numbers** run eastward from the 180th meridian, always with two digits: **01** to **12** in the 2-hour belts and **01** to **06** in the 4-hour belts.
- **Caps** have no sectors, so their IDs are just **N6** and **S6**.

> [!IMPORTANT]
> N and S mean magnetic hemispheres, not geographic ones.

> *Example:* Paris is in **N3-07**. Quito, almost on the geographic equator, is in **N1-04**, because the magnetic equator passes about 11\u00b0 south of it.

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

- [`grid.py`](grid.py) holds what the scripts share: the epoch, the 300 km height, the belt table and the code that traces a magnetic parallel.
- [`belts.py`](belts.py) draws the 12 magnetic parallels that bound the belts (\u00b15\u00b0, \u00b125\u00b0, \u00b135\u00b0, \u00b150\u00b0, \u00b160\u00b0 and \u00b174\u00b0, epoch 2025) as lines in `out/belts.geojson`.
- [`zones.py`](zones.py) draws the 110 zones as polygons in `out/zones.geojson`, each with its ID, belt and edges.

Outputs go to `out/`, which git ignores, as GeoJSON in WGS 84 longitude and latitude.