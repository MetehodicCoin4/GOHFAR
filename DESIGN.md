# Design

This document's goal is to explain why GOHFAR's zones are drawn the way they are. The [README](README.md) gives the overview; this file gives the reasoning and the numbers behind each choice.

## Coordinates

Belts follow **quasi-dipole (QD) magnetic latitude**, computed at **300 km** from **IGRF-14** for **2025.0**. Sectors follow ordinary geographic longitude.

### Why magnetic latitude

Earth's magnetic field organizes the ionosphere, because its charged particles move along field lines. The equatorial crests, the mid-latitude trough, the auroral oval and the polar caps all follow magnetic latitude, and geographic latitude misplaces them:

| Place | Geographic latitude | QD latitude |
| --- | --- | --- |
| Reykjavik | 64.2°N | 64.1° |
| London | 51.5°N | 47.6° |
| Kyiv | 50.5°N | 46.5° |
| New York | 40.7°N | 48.8° |
| Tokyo | 35.7°N | 28.8° |
| Singapore | 1.4°N | -5.9° |
| Quito | 0.2°S | 10.4° |
| Cape Town | 33.9°S | -41.7° |

*QD latitude at 300 km for 2025.0. Negative means magnetic south.*

New York lies 10° south of Kyiv but 2° north of it magnetically. Singapore and Quito, both close to the geographic equator, sit on opposite sides of the magnetic one.

### Why quasi-dipole

A tilted dipole, the textbook model of Earth's field, fixes only part of this, because the real field is uneven. Along the 60th magnetic parallel north, dipole latitude from IGRF-14's own dipole term ranges from 54.7° over central Siberia to 65.6° southeast of Greenland.

QD coordinates ([Richmond, 1995](https://doi.org/10.5636/jgg.47.191)) follow the real field. A point's field line is traced up to its apex, its highest point, at height *h*<sub>A</sub>. The point, at height *h*, then gets the latitude *λ* that a dipole field line with the same apex would give it ([Laundal and Richmond, 2017](https://doi.org/10.1007/s11214-016-0275-y)):

cos<sup>2</sup> *λ* = (*R*<sub>E</sub> + *h*) / (*R*<sub>E</sub> + *h*<sub>A</sub>)

*R*<sub>E</sub> is Earth's mean radius, 6,371.009 km, and *λ* is positive in the northern magnetic hemisphere.

QD is defined everywhere and was designed for the ionosphere. The main alternative, AACGM-v2 ([Shepherd, 2014](https://doi.org/10.1002/2014JA020264)), agrees with it within about 1° at high latitudes: our 60th and 74th magnetic parallels lie at AACGM 60.6° to 60.8° and 74.3° to 74.5°. But AACGM has gaps at low latitudes. At 300 km it has no value from 2°N to 20°N along the Greenwich meridian, so it cannot draw the equatorial belt, and using it only near the poles would leave a seam where the two systems meet.

### Why 300 km

QD latitude depends on height, so the belts need a fixed one. 300 km is a typical height of the F2 peak, the layer that reflects long-distance shortwave. The choice matters little: at 250 or 350 km, no edge moves by more than 0.27° (30 km), and at 200 or 400 km, by no more than 0.56° (62 km).

### Why IGRF-14 for 2025.0

IGRF-14 ([Beggan et al., 2026](https://doi.org/10.1186/s40623-025-02360-0)) is the international reference model of Earth's main magnetic field, produced by IAGA. It runs from 1900 to 2025, with a forecast to 2030. GOHFAR computes QD from it with [apexpy](https://github.com/aburrell/apexpy), which uses the method of [Emmert et al. (2010)](https://doi.org/10.1029/2010JA015326).

The field drifts, so the shapes are drawn for one epoch, 2025.0. By IGRF-14's forecast, the edges move by up to 1.2° (130 km) between 2025 and 2030, fastest along the magnetic equator over South America, and by 0.2° to 0.5° from the 50th magnetic parallels poleward.

### Longitude stays geographic

Sectors use plain geographic longitude, because the sun, not the field, sets day and night, and broadcast schedules run on clock time. 15° of longitude is one hour of local time. [Sectors](#sectors) explains their widths.