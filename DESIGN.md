# Design

This document's goal is to explain GOHFAR's design choices. The [README](README.md) gives the overview; this file gives the reasoning and the numbers behind each choice.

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

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="https://raw.githubusercontent.com/MetehodicCoin4/GOHFAR/main/maps/globe-ortho-dark.png">
  <img width="440" alt="Globe centered on the Atlantic: the magnetic parallels between the belts run lower over the Americas than over Europe and Africa, crossed by dashed sector meridians" src="https://raw.githubusercontent.com/MetehodicCoin4/GOHFAR/main/maps/globe-ortho-light.png">
</picture>

*Orthographic projection, which shows Earth as seen from far away, centered on 30°W, 20°N, over the Atlantic, where the belts tilt most. Dashed lines mark the sector edges.*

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

Sectors use plain geographic longitude, because the sun, not the field, sets day and night, and broadcast schedules run on clock time. 15° of longitude is one hour of local time. [Sectors](#sectors) explains their width.

## Belts

Belts run between magnetic parallels and mirror each other across the magnetic equator. Each holds one part of the ionosphere's structure, and each edge sits between ionospheric features rather than on one, so a feature shifting with the season, the solar cycle or a storm mostly stays in its belt. The edges don't move with conditions, so schedules, reports and statistics made at different times line up. Where a feature is right now, such as tonight's auroral oval, belongs in a separate layer on top of the zones.

At 300 km, every point on a magnetic parallel lies on a field line with the same apex height (see [Why quasi-dipole](#why-quasi-dipole)), so each belt is a shell of field lines. Both ends of a field line share the same QD latitude, north and south, so N3 and S3, for example, are the two ends of one shell. Charged particles move along field lines, which is why most features come in such pairs.

| Belt | QD latitude | Apex height | Holds |
| --- | --- | --- | --- |
| Equatorial (EQ) | 5°S to 5°N | 300 to 350 km | the fountain and the electrojet |
| Crest (N1, S1) | 5° to 25° | 350 to 1,750 km | the two crests of the equatorial anomaly |
| Lower Mid-Latitude (LML) (N2, S2) | 25° to 35° | 1,750 to 3,570 km | the crests' reach in storms |
| Upper Mid-Latitude (UML) (N3, S3) | 35° to 50° | 3,570 to 9,770 km | the first mid-latitudes storms reach |
| Sub-Auroral (N4, S4) | 50° to 60° | 9,770 to 20,300 km | the plasmapause and the trough |
| Auroral (N5, S5) | 60° to 74° | 20,300 to 81,400 km | the auroral oval |
| Cap (N6, S6) | 74° to 90° | above 81,400 km | the open field lines of the polar cap |

*Apex heights from the QD formula at 300 km. IGRF models only the field from inside Earth, and far out, currents in space stretch the real field lines, so the last two rows are model values.*

Papers give high-latitude boundaries in corrected geomagnetic (CGM) or invariant latitude, which mark a field line where it meets the ground. At 300 km the same line sits 0.4° to 1.1° closer to the equator, between 74° and 50°. The numbers below are converted with cos *λ* = √(1 + *h*/*R*<sub>E</sub>) cos *Λ*, where *Λ* is the paper's latitude.

### Equatorial (EQ)

At the magnetic equator the field lines run horizontally. By day, an eastward electric field lifts plasma there onto higher field lines, and it slides down them to both sides: the fountain effect ([Rishbeth, 2000](https://doi.org/10.1007/s00585-000-0730-6)). The F2 layer over the equator thins, typically to about 30% below the two crests of the equatorial ionization anomaly that build up on either side. The equatorial electrojet, a strong daytime current, flows within 3° of the magnetic equator ([Yamazaki and Maute, 2017](https://doi.org/10.1007/s11214-016-0282-z)).

After sunset the layer here often turns unstable and breaks up into plasma bubbles, which ionosondes record as spread F. The bubbles form here, but they do most of their harm in the crest belt.

The edges at 5° sit between the electrojet and the crests, which stay near 10° to 20° when the field is quiet ([Karan et al., 2024](https://doi.org/10.1029/2024GL110632)).

### Crest (N1, S1)

The two crests hold the densest F2 plasma on Earth, and so support the highest usable frequencies. When the field is quiet they sit near 10° to 20° ([Karan et al., 2024](https://doi.org/10.1029/2024GL110632)), farther out when the sun is more active ([Zhao et al., 2009](https://doi.org/10.5194/angeo-27-3861-2009)). The field lines that feed them peak at about 500 to 1,200 km.

After sunset the crests also get the strongest scintillation, the rapid fading of signals that pass through irregular plasma. Bubbles rise over the equator and stretch along their field lines to both sides, where the dense plasma around the crests makes them hit hardest. Over South America, GPS scintillation stayed within the crests' outer flanks on 90% of days and reached 20° or more on 22% ([Valladares et al., 2004](https://doi.org/10.5194/angeo-22-3155-2004)).

### Lower Mid-Latitude (LML) (N2, S2)

This belt lies beyond the crests' quiet range but within their reach. When the sun is active their outer flanks spread into it, and storms push the crests themselves in. Strong storms can move them 10° to 15° poleward ([Astafyeva, 2009](https://doi.org/10.5194/angeo-27-1175-2009)): a moderate storm in 2023 took them to about 25°, and the May 2024 superstorm to about 35°S and 38°N ([Karan et al., 2024](https://doi.org/10.1029/2024GL110632), measured in QD).

35° is a reasoned split inside a gradual region, not a sharp feature. It marks how far the crests reach in all but the most extreme storms, and it divides the mid-latitudes into a lower part that feels the equator's fountain and an upper part that storms from the auroral side reach first.

### Upper Mid-Latitude (UML) (N3, S3)

Storms reach this belt first among the mid-latitudes. Heating in the auroral zone lowers the ratio of oxygen to nitrogen in the upper atmosphere, storm winds carry the change toward the equator at 50 to 300 m/s, and the F2 layer thins with it in a long-lasting "negative phase" ([Berényi et al., 2023](https://doi.org/10.3389/fspas.2023.1092850)). At one European station during the March 2015 storm, the F2 layer's critical frequency, foF2, fell by up to 50%, and the usable frequencies with it ([Tsagouri, 2022](https://doi.org/10.3390/atmos13020346)). The change grows with storm strength and reaches lower latitudes in summer and in the early morning.

### Sub-Auroral (N4, S4)

Its field lines peak 2.5 to 4.2 Earth radii from Earth's center. That is where the plasmasphere, the dense, cold plasma that rotates with Earth, ends during moderate to strong activity. The foot of its edge, the plasmapause, lies in this belt from midnight to mid-afternoon whenever the highest Kp (the 0 to 9 index of geomagnetic activity) of the previous 24 hours is between 3.1 and 6.7 ([Carpenter and Anderson, 1992](https://doi.org/10.1029/91JA01548)). The mid-latitude trough, a night-time gap in the F layer, forms on about the same field lines ([Yizengaw and Moldwin, 2005](https://doi.org/10.1029/2005GL022854)). At local midnight in winter and at the equinoxes, it lies in this belt from Kp 2.1 to 6.7 ([Köhnlein and Raitt, 1977](https://doi.org/10.1016/0032-0633(77)90069-1)). Shortwave signals that travel along the trough at night often arrive tens of degrees off the great-circle direction, except in summer ([Siddle et al., 2004](https://doi.org/10.1029/2004RS003049)).

When the field is quiet, both features lie a few degrees poleward of 60°. They reach 50° only when Kp nears 7, which happens in about 1% of three-hour periods by [NOAA's storm counts](https://www.spaceweather.gov/noaa-scales-explanation).

### Auroral (N5, S5)

This is the auroral oval, where particles from the magnetosphere rain into the upper atmosphere. At local midnight its equatorward edge reaches 60° at a Kp of about 3 to 4: 3.7 in a fit to DMSP satellite data ([Madden and Gussenhoven, 1990](https://apps.dtic.mil/sti/pdfs/ADA232845.pdf)) and 3.2 in Starkov's oval model ([Sigernes et al., 2011](https://doi.org/10.1051/swsc/2011003)). At Kp 5 it lies at about 56° to 58°, and by the same NOAA counts, Kp reaches 5 or more in about 8% of three-hour periods. Its poleward edge at midnight stays between 70° and 73° from Kp 2 to 5.

On the day side the oval runs higher, at 73° to 76° when Kp is 2 or 3, so there it straddles the cap edge. Fixed belts can't follow that day-night shift, and 74° is also the polar cap's typical edge (see [Cap](#cap-n6-s6)).

For shortwave, the oval brings absorption and fading. ITU-R P.533, the ITU's method for predicting HF propagation, adds up to 21 dB of loss on paths through auroral latitudes ([ITU-R P.533](https://www.itu.int/rec/R-REC-P.533/en)).

### Cap (N6, S6)

Poleward of the oval, most field lines are open: they connect to the solar wind instead of returning to Earth. [Burrell et al. (2020)](https://doi.org/10.5194/angeo-38-481-2020) take 74° as the polar cap's typical edge, about 73.6° in QD at 300 km. Open field lines let energetic particles from the sun straight in, so in solar radiation storms [NOAA](https://www.spaceweather.gov/noaa-scales-explanation) expects degraded HF through the polar regions at level S3 and blackout at S4.

The cap edge can't go above 74°. The geographic South Pole sits at QD -74.76° (2025.0) and moves about 0.014° a year deeper into the cap. With a 75° edge it would fall just outside the southern cap, and all twelve sectors of the S5 belt would meet there.

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="https://raw.githubusercontent.com/MetehodicCoin4/GOHFAR/main/maps/caps-laea-dark.png">
  <img alt="Two polar maps, north and south, with the caps N6 and S6 hatched and the zones around them labeled with their IDs" src="https://raw.githubusercontent.com/MetehodicCoin4/GOHFAR/main/maps/caps-laea-light.png">
</picture>

*Lambert azimuthal equal-area projection, which keeps areas true, from each pole out to 35° latitude. Hatching marks the caps, and crosses mark the geographic poles.*

## Sectors

Sectors cut the belts along meridians, so each holds a fixed range of local time (see [Longitude stays geographic](#longitude-stays-geographic)). Every belt except the caps has **12 sectors of 30°**, two hours of local time each, with edges on every 30th meridian from the 180th. That makes 132 zones, plus the two caps.

The README's [Sectors table](README.md#sectors) gives each one's local mean time and longitudes.

### Why two hours

Local time changes smoothly with longitude, so the width is a choice of resolution rather than a physical boundary. At any moment, local time inside a 30° sector spans two hours, and inside a half, one.

Most of the belts' features change around sunrise, sunset or midnight and then hold for hours (see [Belts](#belts)), so a two-hour sector keeps a zone close to one stage of the day. One-hour sectors would follow them more closely but double the 132 zones to 264; halves give one hour where a finer aim is needed.

### Why the same width in every belt

The sub-auroral and auroral belts could take wider sectors, since their zones come out smaller. One width everywhere instead keeps every sector edge running unbroken from one cap to the other, so each zone has exactly one neighbor across each belt edge, and a sector number means the same longitudes in every belt.

The cost is size. Measured on the WGS84 ellipsoid, zones in the sub-auroral and auroral belts average 2.0 to 2.4 million km², against 3.0 to 4.7 million in the mid-latitude belts. The smallest, in the southern auroral belt, covers 0.82 million km² over Antarctica and reaches within a degree of the South Pole.

### Why not magnetic local time

Magnetic local time (MLT) orders data by the sun's position in magnetic coordinates: it measures a place's magnetic longitude from that of the point under the sun ([Laundal and Richmond, 2017](https://doi.org/10.1007/s11214-016-0275-y)). Magnetic longitude is reckoned around the magnetic pole, which is offset from the geographic one, so a place's MLT runs ahead of or behind its solar time by an amount that changes through the day. A sector fixed to geographic meridians therefore covers a range of MLT that shifts with the hour, and one fixed to magnetic meridians would do the same with solar time. Only one can be fixed, and the sun sets day and night.

### Why the caps stay whole

The caps' field lines are mostly open to the solar wind, and the space weather that comes down them, such as the HF blackout of a severe solar radiation storm, covers the polar regions as a whole (see [Cap](#cap-n6-s6)). So there, the hour matters far less than in the belts.

Sectors would also fit the caps badly. They all meet at the geographic pole, but each cap is centered on the magnetic pole, so the geographic pole lies off center, and in the south just inside the cap's edge. Twelve sectors would cut the southern cap into pieces from about 2,200 km² to 2.73 million km², and the northern cap into pieces from 0.42 to 1.72 million km².

## Zones and halves

A zone is the part of one belt inside one sector, bounded by two magnetic parallels and two meridians, and each cap is a zone of its own: **134** zones in all. Together they cover the globe without gaps or overlaps.

### Why zones differ in size

Measured on the WGS84 ellipsoid, zones range from 0.82 to 8.61 million km², and the caps cover 9.70 million km² in the south and 10.07 million in the north. A zone's size depends on how much QD latitude its belt spans, how close together the meridians run at its latitude, and how far the uneven field stretches or squeezes the belt there. The crest belts span 20° of QD latitude, the most of any belt, so their zones average 6.7 million km² in the north and 7.1 million in the south. The largest zone covers most of eastern Brazil, where the southern crest belt stretches across 39° of geographic latitude.

Across all 134, zones average 3.81 million km², against 6.0 million for CIRAF's 85 zones ([ITU-R SM.1413-4](https://www.itu.int/rec/R-REC-SM.1413/en)).

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="https://raw.githubusercontent.com/MetehodicCoin4/GOHFAR/main/maps/sizes-eqearth-dark.png">
  <img alt="World map of the 134 GOHFAR zones, each textured by its area, from blank for the smallest to solid gray for the largest, with their IDs" src="https://raw.githubusercontent.com/MetehodicCoin4/GOHFAR/main/maps/sizes-eqearth-light.png">
</picture>

*Equal Earth projection, which keeps areas true but distorts shapes toward the poles.*

### Halves

Each zone splits at its middle meridian into a west and an east half, 15° wide. The split runs only along a meridian, because a split by latitude would cut across the feature its belt holds, while the belt edges were placed to sit between features (see [Belts](#belts)). The caps stay whole (see [Why the caps stay whole](#why-the-caps-stay-whole)).

That makes **264** halves plus the two caps. Each half lies inside one zone, and a zone's two halves fill it exactly.

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="https://raw.githubusercontent.com/MetehodicCoin4/GOHFAR/main/maps/halves-patterson-dark.png">
  <img alt="World map of the 264 GOHFAR halves and the two caps, each labeled with its ID, with dashed lines splitting every zone at its middle meridian" src="https://raw.githubusercontent.com/MetehodicCoin4/GOHFAR/main/maps/halves-patterson-light.png">
</picture>

*Patterson projection, which enlarges areas toward the poles. Dashed lines split each zone into its west and east halves.*

## IDs

A zone's ID is its **belt code, a hyphen and its two-digit sector number**. A half adds W or E, and the caps are just N6 and S6.

> *Example:* Paris is in **N3-07**, in half N3-07W.

### Why IDs say where a zone is

A CIRAF zone number has to be looked up on the map in [ITU-R SM.1413-4](https://www.itu.int/rec/R-REC-SM.1413/en). A GOHFAR ID says where the zone is: the belt code gives the magnetic hemisphere and how far from the magnetic equator the zone lies, and the sector number gives its longitude, and with it the local time. Neighbors follow from the ID too:

> *Example:* N3-07's eastern neighbor is N3-08, and its poleward neighbor is N4-07.

### Why N and S follow the magnetic equator

The belts mirror each other across the magnetic equator, and N3 and S3, for example, are the two ends of one shell of field lines (see [Belts](#belts)). So N and S name magnetic hemispheres, not geographic ones: Singapore, at 1.4°N, is in S1-10.

### Why numbering starts at the 180th meridian

The numbers have to wrap from 12 back to 01 somewhere. Starting at Greenwich would put that jump right through Spain and France, so neighbors in western Europe would be numbered 12 and 01. Starting at the 180th meridian puts it over the Pacific, where little land lies. It also matches the common world map that starts at the 180th meridian, where the sectors read 01 to 12 from left to right.

So 01 runs from 180° to 150°W, 07 starts at Greenwich, and 12 ends back at 180°, with numbers rising eastward as local time does. Two digits keep every zone ID outside the caps five characters long, so IDs sort in order as text, and capitals, digits and a hyphen work unchanged in file names, URLs and databases.

### Why IDs never change

A zone's definition, its belt edges in QD latitude and its sector meridians, never changes, so neither does its ID. When the shapes are redrawn for a new IGRF epoch, the edges move on the map (see [Why IGRF-14 for 2025.0](#why-igrf-14-for-20250)), but every zone keeps its ID, and no ID ever passes to another zone. IDs are fixed from the first public release.

## Geometry

The shapes are GeoJSON in WGS 84 longitude and latitude ([RFC 7946](https://www.rfc-editor.org/rfc/rfc7946)), built from **12 magnetic parallels traced every 0.5° of QD longitude**.

### Tracing the magnetic parallels

Each magnetic parallel starts as 720 points of constant QD latitude at 300 km, one every 0.5° of QD longitude, converted to geographic coordinates with [apexpy](https://github.com/aburrell/apexpy). Ordered by longitude, they give the parallel's latitude at any meridian by linear interpolation. That works because every parallel runs steadily eastward: each step moves at least 0.25° east, and the tightest spot is on the 74th magnetic parallel south.

Along any meridian, an outline is at most 120 m off the true parallel it follows. The 74th magnetic parallel south is the exception: it passes 89 km from the South Pole, where one step spans up to 10.2° of longitude, and outlines along it are up to 370 m off.

### Outlines

A zone's outline runs east along its southern parallel, back west along its northern one, and closes along its two meridians, so every outline turns counterclockwise, as GeoJSON requires ([RFC 7946, section 3.1.6](https://www.rfc-editor.org/rfc/rfc7946#section-3.1.6)). Its vertices are the traced points between its meridians plus one on every 15° meridian. Neighbors build their shared edge from the same points, so the two copies match exactly, and the 15° vertices are where halves split. A cap's outline runs along its parallel and closes along the pole. Because the 180th meridian is a sector edge, no outline crosses it, so none needs the cut that GeoJSON asks for there ([RFC 7946, section 3.1.9](https://www.rfc-editor.org/rfc/rfc7946#section-3.1.9)).

Coordinates are rounded to 5 decimals, about 1 m; GeoJSON puts 6 decimals at about 10 cm ([RFC 7946, section 11.2](https://www.rfc-editor.org/rfc/rfc7946#section-11.2)).

### Checks

checks.py tests the files before each release. The counts and IDs must be complete and unique, and every outline must turn counterclockwise. Every edge away from the map's border, the 180th meridian and the poles, must appear exactly once in each direction, so neighbors meet with no gap. The areas, in square degrees, must add up to 64,800, the whole 360° by 180° map, so nothing overlaps. And each zone's halves must rebuild exactly its outline.

## Revisions

The shapes are redrawn only when IGRF itself is revised, usually **every five years** ([Beggan et al., 2026](https://doi.org/10.1186/s40623-025-02360-0)), and each time for the new model's epoch, so after 2025.0 the next shapes will be drawn for 2030.0. Every zone, half and magnetic parallel records the **IGRF epoch** its shape was drawn for, in `igrf_epoch`, and the **release version** it belongs to, in `release_ver`.

### Why revisions follow IGRF

Following IGRF tells everyone in advance when the shapes will change. The alternative, redrawing whenever an edge drifts more than about 0.5°, would be set off by the fastest-moving spot about two years into each cycle, at a time set by the field rather than a calendar. The cost is that each release falls behind the field over its five years, by up to 1.2° at the worst spot (see [Why IGRF-14 for 2025.0](#why-igrf-14-for-20250)). Drawing each release for the middle of its five years would halve that, but it would rest on IGRF's forecast rather than its model at the epoch, and `igrf_epoch` would no longer name an IGRF epoch.

### Release versions

`release_ver` is text such as 1.0. Its first number goes up whenever any shape changes, with a new epoch or a fix to the geometry, and its second when only the fields change. Anyone who has worked out which points or squares fall in which zones can tell from the number alone whether to do it again. It is text because, as numbers, 1.10 and 1.1 are equal, so the tenth change to the fields would look like the first. checks.py makes sure every file of a release carries the same `igrf_epoch` and `release_ver`.

### Why the shapes decide

Which zone a place is in comes from the shapes of the release in use, not from a fresh QD calculation. The two can disagree near an edge: by up to 120 m for the same epoch, or 370 m near the South Pole (see [Tracing the magnetic parallels](#tracing-the-magnetic-parallels)), and by far more for any other date, because the field keeps drifting. With the shapes as the reference, everyone using a release gets the same answer, with or without apexpy, and a place's zone can change only with a new release. A zone's definition, its belt edges in QD latitude and its sector meridians, stays the same across releases, and so does its ID (see [Why IDs never change](#why-ids-never-change)).