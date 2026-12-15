GOHFAR {version}
Global Open HF Area Reference

GOHFAR aims to be an open alternative to the ITU's CIRAF zones. It
divides the whole Earth into zones that follow the structure of the
ionosphere, which shapes how shortwave propagates.

Belts run between magnetic parallels: lines of constant quasi-dipole
(QD) magnetic latitude, computed at 300 km from IGRF-14 for 2025.0.
The parallels at 5, 25, 35, 50, 60 and 74 degrees north and south
make 13 belts. Sectors run between meridians, 30 degrees (2 hours of
local time) wide, numbered 01 to 12 eastward from the 180th meridian.
A zone is the part of a belt within one sector, except for the two
caps poleward of the 74th magnetic parallels, which stay whole. That
makes 134 zones. Every zone but the caps splits at its middle
meridian into a west and an east half, for 264 halves.

A zone's ID is its belt's code and its sector's number, like N3-07,
which holds Paris. The caps are N6 and S6, and a half adds W or E,
like N3-07W. N and S mean magnetic hemispheres, not geographic ones.

Every decision behind GOHFAR is explained, with sources, at
https://github.com/MetehodicCoin4/GOHFAR


FILES

gohfar.gpkg
    A GeoPackage with three layers: zones, halves and belts. It opens
    in QGIS, ArcGIS Pro and other GIS programs. In QGIS, the layers
    arrive already styled.

gohfar.kmz
    The same three layers as folders, for Google Earth on the web or
    the desktop app. Halves start switched off; tick their folder to
    show them.

geojson/
    zones.geojson, halves.geojson and belts.geojson, each with its
    QGIS style next to it as a .qml file. QGIS loads a style by itself
    when it has the same name as the data file. A zone's or half's
    GeoJSON id is its ID.

shapefile/
    The three layers as Shapefiles (.shp, .shx, .dbf, .prj and .cpg),
    with the same QGIS styles. Shapefile field names stop at 10
    characters, so qd_lat_south, qd_lat_north and release_ver become
    qd_lat_sou, qd_lat_nor and release_ve. Shapefiles can't store an
    empty value either, so the caps' sector_num and side are left
    blank. QGIS reads them as empty; some programs show the blank
    sector_num as 0.

maps/
    Seven maps, each in a light and a dark theme, as 7040 px PNGs,
    plus a PDF of each light map:
      grid-patterson      the belts and sectors
      zones-patterson     every zone with its ID
      halves-patterson    every half with its ID
      caps-laea           both polar regions, out to 35 degrees
                          latitude, with the caps hatched
      n6-laea, s6-laea    the north and the south polar region alone
      sizes-eqearth       every zone textured by its area
    A map's name gives its content, projection and theme. The
    projections are Patterson, Lambert azimuthal equal-area (laea)
    and Equal Earth (eqearth).

All coordinates are WGS 84 longitude and latitude (EPSG:4326).


FIELDS

Every zone and half carries these fields:

    zone_id        the zone's ID; in a half, the zone it belongs to
    half_id        halves only: the half's own ID
    belt_code      the belt's code, like N3
    belt_name      the belt's name, like Upper Mid-Latitude
    sector_num     the sector's number, 1 to 12; empty for the caps
    side           halves only: W or E; empty for the caps
    qd_lat_south   the QD latitude of the southern edge
    qd_lat_north   the QD latitude of the northern edge
    lon_west       the longitude of the western edge
    lon_east       the longitude of the eastern edge
    igrf_epoch     the IGRF epoch the shapes were drawn for, 2025.0
    release_ver    the release, as text: {version}

The belt lines carry qd_lat, igrf_epoch and release_ver.

In a release number, the first part goes up when any shape changes,
and the second when only the fields change.


LICENSE

Everything here is under CC BY 4.0:
https://creativecommons.org/licenses/by/4.0/

You may use, share and adapt it for any purpose, as long as you
credit GOHFAR, link the license and say what you changed. For
example:

    From GOHFAR {version} (https://github.com/MetehodicCoin4/GOHFAR),
    CC BY 4.0.

The maps take their land from Natural Earth, which is in the public
domain, and set their text in B612, under the SIL Open Font License
1.1. The code that builds all of this is in the repository, under the
MIT License.