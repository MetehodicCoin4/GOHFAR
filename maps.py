import json
from pathlib import Path

import numpy as np
import shapely
from matplotlib import font_manager, patheffects, rcParams
from matplotlib.backends.backend_agg import FigureCanvasAgg
from matplotlib.collections import LineCollection
from matplotlib.figure import Figure
from matplotlib.patches import Circle, PathPatch, Rectangle
from matplotlib.path import Path as MplPath
from PIL import Image
from pyproj import Geod, Transformer
from shapely import affinity
from shapely.geometry import LineString, Polygon, shape
from shapely.ops import polylabel

LAND_FILE = "/usr/local/share/ne_50m_land.geojson"
FONT_FILE = "/usr/local/share/B612-Regular.ttf"
BOLD_FILE = "/usr/local/share/B612-Bold.ttf"
THEMES = {
    "light": dict(paper="white", ink="#111111", hair="#9A9A9A", land="#B5B5B5", foot="#8A8A8A", halo="white"),
    "dark": dict(paper="none", ink="#E6E6E6", hair="#5C5C5C", land="#555555", foot="#808080", halo="#111111"),
}
MARK = {"light": "#6A6A6A", "dark": "#8A8A8A"}
FILL = {"light": "#BDBDBD", "dark": "#575757"}
DPI = {"maps": 200, "out/maps": 800}
SEP = "  \N{MIDDLE DOT}  "
WIDTH_IN = 8.8
PATTERSON = "+proj=patterson +datum=WGS84"
EQUAL_EARTH = "+proj=eqearth +datum=WGS84"
RIM = 35
BREAKS = (2, 4, 6, 8)
GEOD = Geod(ellps="WGS84")
CENTER = (-30, 20)
SPHERE = 6371008.8
DASH = (0, (8, 4))

for path in (FONT_FILE, BOLD_FILE):
    font_manager.fontManager.addfont(path)
FONT = font_manager.FontProperties(fname=FONT_FILE).get_name()
rcParams["lines.scale_dashes"] = False


def features(path):
    return json.loads(Path(path).read_text())["features"]


def track(belt):
    points = np.vstack(belt["geometry"]["coordinates"])
    return points[np.argsort(points[:, 0])].T


zones = features("out/zones.geojson")
belts = features("out/belts.geojson")
halves = features("out/halves.geojson")
land = shapely.orient_polygons([shape(f["geometry"]) for f in features(LAND_FILE)])
props = [z["properties"] for z in zones]
rows = sorted({(p["qd_lat_south"], p["qd_lat_north"], p["belt_code"], p["sector_num"] is None) for p in props})
sectors = sorted({(p["sector_num"], p["lon_west"], p["lon_east"]) for p in props if p["sector_num"]})
tracks = {b["properties"]["qd_lat"]: track(b) for b in belts}


def zone_ring(z):
    return shapely.segmentize(shape(z["geometry"]), 0.25).exterior.coords


def edge_lat(qd_lat, lon):
    if abs(qd_lat) == 90:
        return qd_lat
    lons, lats = tracks[qd_lat]
    return float(np.interp(lon, lons, lats))


def projection(proj):
    transformer = Transformer.from_crs("EPSG:4326", proj, always_xy=True)
    return lambda points: np.column_stack(transformer.transform(*np.asarray(points, dtype=float).T))


def border(project, steps=721):
    lat = np.linspace(-90, 90, steps)
    lon = np.linspace(-180, 180, steps)
    return project(np.vstack([
        np.column_stack([np.full(steps, -180), lat]),
        np.column_stack([lon, np.full(steps, 90)]),
        np.column_stack([np.full(steps, 180), lat[::-1]]),
        np.column_stack([lon[::-1], np.full(steps, -90)]),
    ]))


def land_outline(project, geoms=land):
    parts = shapely.get_parts(geoms)
    rings = [project(ring.coords) for part in parts for ring in [part.exterior, *part.interiors]]
    codes = [[MplPath.MOVETO] + [MplPath.LINETO] * (len(ring) - 2) + [MplPath.CLOSEPOLY] for ring in rings]
    return MplPath(np.concatenate(rings), np.concatenate(codes))


def coastlines(project, geoms):
    inside = shapely.box(-180 + 1e-6, -90 + 1e-6, 180 - 1e-6, 90 - 1e-6)
    lines = shapely.get_parts(shapely.intersection(shapely.boundary(geoms), inside))
    return [project(line.coords) for line in lines]


def meridian(south, north, lon):
    return [(lon, lat) for lat in np.linspace(edge_lat(south, lon), edge_lat(north, lon), 50)]


def sector_edges(sign=0):
    return [
        meridian(south, north, lon)
        for south, north, _, cap in rows if not cap and (south + north) * sign >= 0
        for _, lon, _ in sectors
    ]


def clip_lines(lines, area):
    parts = shapely.get_parts(shapely.intersection([LineString(line) for line in lines], area))
    return [np.asarray(part.coords) for part in parts[shapely.length(parts) > 0]]


def draw_grid(ax, project, colors, sign=0, area=None, dashed=False):
    parallels = [
        part for b in belts if b["properties"]["qd_lat"] * sign >= 0
        for part in b["geometry"]["coordinates"]
    ]
    meridians = sector_edges(sign)
    if area is not None:
        parallels, meridians = clip_lines(parallels, area), clip_lines(meridians, area)
    ax.add_collection(LineCollection(
        [project(m) for m in meridians], colors=colors["ink"], linewidths=0.45,
        linestyles=DASH if dashed else "solid",
    ))
    ax.add_collection(LineCollection(
        [project(p) for p in parallels], colors=colors["ink"], linewidths=0.9, capstyle="round",
    ))


def add_footer(fig, side, colors):
    release, epoch = props[0]["release_ver"], props[0]["igrf_epoch"]
    footer = SEP.join(["GOHFAR", f"IGRF Epoch {epoch:g}", f"Version {release}", "CC BY 4.0"])
    fig.text(
        side / WIDTH_IN, 0.13 / fig.get_figheight(), footer, fontsize=6.5, family=FONT, color=colors["foot"],
        va="center",
    )


def label_style(colors, size=7):
    return dict(
        fontsize=size, family=FONT, color=colors["ink"], ha="center", va="center", rotation_mode="anchor",
        path_effects=[patheffects.withStroke(linewidth=1.8, foreground=colors["halo"])],
    )


def upright(direction):
    return 90 - (90 - np.degrees(np.arctan2(direction[1], direction[0]))) % 180


def sector_label(ax, project, renderer, z, style):
    p = z["properties"]
    south, north = p["qd_lat_south"], p["qd_lat_north"]
    west, east = p["lon_west"], p["lon_east"]
    area = Polygon(project(zone_ring(z)))
    lons = (west + east) / 2 + (east - west) / 4 * np.array([-1, 0, 1])
    mid = sum(project([(x, edge_lat(q, x)) for x in lons]) for q in (south, north)) / 2
    outer, inner = project([(lons[1], edge_lat(q, lons[1])) for q in sorted((south, north), key=abs)])
    along = (inner - outer) / np.hypot(*(inner - outer))
    label = ax.text(*mid[1], z["id"], **style)
    (x0, y0), (x1, y1) = ax.transData.inverted().transform(label.get_window_extent(renderer))
    w, h = x1 - x0, y1 - y0
    for center, angle in (
        (mid[1], 0),
        (mid[1], upright(mid[2] - mid[0])),
        (outer + along * (w + h) / 2, upright(along)),
    ):
        box = affinity.rotate(shapely.box(-w / 2, -h / 2, w / 2, h / 2), angle, origin=(0, 0))
        if area.contains(affinity.translate(box, *center)):
            break
    label.set_position(center)
    label.set_rotation(angle)


def label_all(ax, project, renderer, items, style):
    for z in items:
        if z["properties"]["sector_num"] is None:
            point = polylabel(Polygon(project(zone_ring(z))), tolerance=1000)
            ax.text(point.x, point.y, z["id"], **style)
        else:
            sector_label(ax, project, renderer, z, style)


def world_axes(proj, theme, side, top, bottom):
    project = projection(proj)
    frame = border(project)
    (x0, y0), (x1, y1) = frame.min(axis=0), frame.max(axis=0)
    map_w = WIDTH_IN - 2 * side
    map_h = map_w * (y1 - y0) / (x1 - x0)
    height = map_h + top + bottom
    fig = Figure(figsize=(WIDTH_IN, height), facecolor=THEMES[theme]["paper"], dpi=max(DPI.values()))
    ax = fig.add_axes((side / WIDTH_IN, bottom / height, map_w / WIDTH_IN, map_h / height))
    ax.set_xlim(x0, x1)
    ax.set_ylim(y0, y1)
    ax.set_axis_off()
    return fig, ax, project, frame


def world_map(proj, theme, side, top):
    colors = THEMES[theme]
    fig, ax, project, frame = world_axes(proj, theme, side, top, bottom=0.32)
    ax.add_patch(PathPatch(
        land_outline(project), facecolor="none", edgecolor=colors["land"], linewidth=0.3,
        hatch="......", hatch_linewidth=0.45,
    ))
    draw_grid(ax, project, colors)
    ax.plot(*frame.T, color=colors["ink"], linewidth=0.7, clip_on=False)
    add_footer(fig, side, colors)
    return fig, ax, project


def grid_map(proj, theme):
    fig, ax, project = world_map(proj, theme, side=0.34, top=0.3)
    colors = THEMES[theme]
    label = dict(
        fontsize=7.5, family=FONT, color=colors["ink"], textcoords="offset points", annotation_clip=False,
    )
    for number, west, east in sectors:
        point = project([((west + east) / 2, 90)])[0]
        ax.annotate(f"{number:02d}", point, xytext=(0, 5), ha="center", va="bottom", **label)
    for south, north, code, _ in rows:
        for lon, dx, ha in ((-180, -6, "right"), (180, 6, "left")):
            point = project([(lon, (edge_lat(south, lon) + edge_lat(north, lon)) / 2)])[0]
            ax.annotate(code, point, xytext=(dx, 0), ha=ha, va="center", **label)
    return fig


def zones_map(proj, theme):
    fig, ax, project = world_map(proj, theme, side=0.12, top=0.12)
    label_all(ax, project, FigureCanvasAgg(fig).get_renderer(), zones, label_style(THEMES[theme]))
    return fig


def halves_map(proj, theme):
    fig, ax, project = world_map(proj, theme, side=0.12, top=0.12)
    splits = [
        meridian(south, north, (west + east) / 2)
        for south, north, _, cap in rows if not cap for _, west, east in sectors
    ]
    ax.add_collection(LineCollection(
        [project(s) for s in splits], colors=MARK[theme], linewidths=0.45, linestyles=DASH,
    ))
    label_all(ax, project, FigureCanvasAgg(fig).get_renderer(), halves, label_style(THEMES[theme], 4.5))
    return fig


def polar_view(ax, sign, theme, renderer, style):
    colors = THEMES[theme]
    project = projection(f"+proj=laea +lat_0={90 * sign} +datum=WGS84")
    rim = abs(project([(0, RIM * sign)])[0, 1])
    ax.set_xlim(-rim, rim)
    ax.set_ylim(-rim, rim)
    ax.set_axis_off()
    south, north = sorted((0, 90 * sign))
    hemisphere = shapely.orient_polygons(shapely.clip_by_rect(land, -180, south, 180, north))
    ax.add_patch(PathPatch(
        land_outline(project, hemisphere), facecolor="none", edgecolor=colors["land"], linewidth=0,
        hatch="......", hatch_linewidth=0.45,
    ))
    coast = coastlines(project, hemisphere)
    ax.add_collection(LineCollection(coast, colors=colors["land"], linewidths=0.3))
    cap = project(np.column_stack(tracks[74 * sign]))
    ax.add_patch(PathPatch(
        MplPath(cap), facecolor="none", edgecolor=MARK[theme], linewidth=0,
        hatch="////", hatch_linewidth=0.4,
    ))
    draw_grid(ax, project, colors, sign)
    disc = Circle((0, 0), rim, transform=ax.transData)
    for artist in [*ax.patches, *ax.collections]:
        artist.set_clip_path(disc)
    ax.add_patch(Circle(
        (0, 0), rim, facecolor="none", edgecolor=colors["ink"], linewidth=0.7, clip_on=False,
    ))
    ax.plot(0, 0, marker="+", markersize=6, markeredgewidth=0.7, color=colors["ink"])
    for z in zones:
        p = z["properties"]
        edge = p["qd_lat_south"] if sign > 0 else p["qd_lat_north"]
        if edge * sign <= 0 or (tracks[edge][1] * sign).min() < RIM:
            continue
        if p["sector_num"] is None:
            point = polylabel(Polygon(cap), tolerance=1000)
            ax.text(point.x, point.y, z["id"], **style)
        else:
            sector_label(ax, project, renderer, z, style)


def polar_map(theme, signs):
    colors = THEMES[theme]
    side, gap, top, bottom = 0.12, 0.3, 0.12, 0.32
    size = (WIDTH_IN - 2 * side - gap * (len(signs) - 1)) / len(signs)
    height = size + top + bottom
    fig = Figure(figsize=(WIDTH_IN, height), facecolor=colors["paper"], dpi=max(DPI.values()))
    renderer = FigureCanvasAgg(fig).get_renderer()
    style = label_style(colors)
    for i, sign in enumerate(signs):
        left = side + i * (size + gap)
        ax = fig.add_axes((left / WIDTH_IN, bottom / height, size / WIDTH_IN, size / height))
        polar_view(ax, sign, theme, renderer, style)
    add_footer(fig, side, colors)
    return fig


def sizes_map(theme):
    colors = THEMES[theme]
    side = 0.12
    fig, ax, project, frame = world_axes(EQUAL_EARTH, theme, side, top=0.12, bottom=0.62)
    textures = [
        dict(facecolor="none"),
        dict(facecolor="none", hatch="//", hatch_linewidth=0.5),
        dict(facecolor="none", hatch="xx", hatch_linewidth=0.5),
        dict(facecolor="none", hatch="......", hatch_linewidth=0.9),
        dict(facecolor=FILL[theme]),
    ]
    for z in zones:
        size = abs(GEOD.geometry_area_perimeter(shape(z["geometry"]))[0]) / 1e12
        texture = textures[sum(size >= b for b in BREAKS)]
        ax.add_patch(PathPatch(
            MplPath(project(zone_ring(z))), edgecolor=MARK[theme], linewidth=0, **texture,
        ))
    coast = coastlines(project, land)
    edges = [project(line) for line in sector_edges()]
    ax.add_collection(LineCollection(coast, colors=colors["halo"], linewidths=1.3))
    ax.add_collection(LineCollection(edges, colors=colors["halo"], linewidths=2))
    ax.add_collection(LineCollection(coast, colors=colors["hair"], linewidths=0.45))
    draw_grid(ax, project, colors)
    ax.plot(*frame.T, color=colors["ink"], linewidth=0.7, clip_on=False)
    label_all(ax, project, FigureCanvasAgg(fig).get_renderer(), zones, label_style(colors, 4.5))
    height = fig.get_figheight()
    names = [f"under {BREAKS[0]}"]
    names += [f"{a}\N{EN DASH}{b}" for a, b in zip(BREAKS, BREAKS[1:])]
    names += [f"{BREAKS[-1]} and over"]
    legend = dict(fontsize=6.5, family=FONT, color=colors["ink"], va="center")
    y, w, h = 0.36, 0.3, 0.18
    fig.text(side / WIDTH_IN, (y + h / 2) / height, "Zone area, million km\N{SUPERSCRIPT TWO}", **legend)
    outline = dict(facecolor="none", edgecolor=colors["ink"], linewidth=0.5)
    for i, (texture, name) in enumerate(zip(textures, names)):
        x = side + 1.75 + i * 1.3
        for box in (dict(edgecolor=MARK[theme], linewidth=0, **texture), outline):
            corner = (x / WIDTH_IN, y / height)
            fig.add_artist(Rectangle(corner, w / WIDTH_IN, h / height, transform=fig.transFigure, **box))
        fig.text((x + w + 0.08) / WIDTH_IN, (y + h / 2) / height, name, **legend)
    add_footer(fig, side, colors)
    return fig


def near_side(center):
    lon0, lat0 = np.radians(center)
    lon = np.linspace(-180, 180, 1441)
    a, b = np.sin(lat0), np.cos(lat0) * np.cos(np.radians(lon) - lon0)
    lat = np.degrees(np.arcsin(np.sin(np.radians(0.01)) / np.hypot(a, b)) - np.arctan2(b, a))
    return Polygon([*zip(lon, lat), (180, 90), (-180, 90)])


def globe(ax, theme, center=CENTER, dashed=True):
    colors = THEMES[theme]
    project = projection(f"+proj=ortho +lon_0={center[0]} +lat_0={center[1]} +R={SPHERE}")
    near = near_side(center)
    ax.set_xlim(-SPHERE, SPHERE)
    ax.set_ylim(-SPHERE, SPHERE)
    ax.set_axis_off()
    shown = shapely.intersection(land, near)
    shown = shapely.orient_polygons(shown[shapely.area(shown) > 0])
    ax.add_patch(PathPatch(
        land_outline(project, shown), facecolor="none", edgecolor=colors["land"], linewidth=0,
        hatch="......", hatch_linewidth=0.45,
    ))
    ax.add_collection(LineCollection(coastlines(project, shown), colors=colors["land"], linewidths=0.3))
    draw_grid(ax, project, colors, area=near, dashed=dashed)
    ax.add_patch(Circle(
        (0, 0), SPHERE, facecolor="none", edgecolor=colors["ink"], linewidth=0.7, clip_on=False,
    ))


def preview_card():
    colors = THEMES["dark"]
    width, height, size, margin = 6.4, 3.2, 2.8, 0.2
    free = width - margin - size
    fig = Figure(figsize=(width, height), facecolor=colors["halo"], dpi=max(DPI.values()))
    globe(fig.add_axes((free / width, margin / height, size / width, size / height)), "dark")
    text = dict(family=FONT, color=colors["ink"], ha="center")
    x = free / 2 / width
    fig.text(x, 1.78 / height, "GOHFAR", fontsize=48, weight="bold", **text)
    fig.text(x, 1.3 / height, "Global Open", fontsize=21.7, **text)
    fig.text(x, 0.91 / height, "HF Area Reference", fontsize=21.7, **text)
    return fig


def globe_map(theme):
    side, size, margin = 3.2, 2.8, 0.2
    fig = Figure(figsize=(side, side), facecolor=THEMES[theme]["paper"], dpi=max(DPI.values()))
    globe(fig.add_axes((margin / side, margin / side, size / side, size / side)), theme)
    return fig


def save_spin(theme):
    colors = THEMES[theme]
    side, top, bottom = 0.12, 0.12, 0.32
    size = WIDTH_IN - 2 * side
    height = size + top + bottom
    grays = [v for g in range(256) for v in (g, g, g)]
    frames = []
    for k in range(24):
        fig = Figure(figsize=(WIDTH_IN, height), facecolor=colors["halo"], dpi=100)
        ax = fig.add_axes((side / WIDTH_IN, bottom / height, size / WIDTH_IN, size / height))
        globe(ax, theme, (172.5 - 15 * k, CENTER[1]), dashed=False)
        add_footer(fig, side, colors)
        canvas = FigureCanvasAgg(fig)
        canvas.draw()
        pixels = np.asarray(canvas.buffer_rgba())[:, :, 0]
        frame = Image.frombytes("P", pixels.shape[::-1], pixels.tobytes())
        frame.putpalette(grays)
        frames.append(frame)
    transparent = {} if theme == "light" else dict(transparency=int(pixels[0, 0]), disposal=2)
    frames[0].save(
        f"maps/spin-ortho-{theme}.gif", save_all=True, append_images=frames[1:], duration=250, loop=0,
        **transparent,
    )


def save(fig, name, theme, sizes=DPI):
    canvas = FigureCanvasAgg(fig)
    for folder, dpi in sizes.items():
        if folder == "out/maps":
            fig.set_facecolor(THEMES[theme]["halo"])
        fig.set_dpi(dpi)
        canvas.draw()
        pixels = np.asarray(canvas.buffer_rgba())
        gray = pixels[:, :, [0, 3]] if fig.get_facecolor()[3] < 1 else pixels[:, :, 0]
        Path(folder).mkdir(parents=True, exist_ok=True)
        Image.fromarray(gray).save(f"{folder}/{name}-{theme}.png")
    if theme == "light":
        fig.savefig(f"out/maps/{name}-light.pdf", metadata={"CreationDate": None})


for theme in THEMES:
    save(grid_map(PATTERSON, theme), "grid-patterson", theme)
    save(zones_map(PATTERSON, theme), "zones-patterson", theme)
    save(halves_map(PATTERSON, theme), "halves-patterson", theme)
    save(polar_map(theme, (1, -1)), "caps-laea", theme)
    save(polar_map(theme, (1,)), "n6-laea", theme)
    save(polar_map(theme, (-1,)), "s6-laea", theme)
    save(sizes_map(theme), "sizes-eqearth", theme)
    fig = globe_map(theme)
    save(fig, "globe-ortho", theme, {f: dpi * WIDTH_IN / fig.get_figwidth() for f, dpi in DPI.items()})
    save_spin(theme)
save(preview_card(), "preview-ortho", "dark")