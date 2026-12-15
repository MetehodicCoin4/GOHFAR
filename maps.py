import json
from pathlib import Path

import numpy as np
import shapely
from matplotlib import font_manager, patheffects
from matplotlib.backends.backend_agg import FigureCanvasAgg
from matplotlib.collections import LineCollection
from matplotlib.figure import Figure
from matplotlib.patches import PathPatch
from matplotlib.path import Path as MplPath
from PIL import Image
from pyproj import Transformer
from shapely.geometry import Polygon, shape
from shapely.ops import polylabel

LAND_FILE = "/usr/local/share/ne_50m_land.geojson"
FONT_FILE = "/usr/local/share/B612Mono-Regular.ttf"
THEMES = {
    "light": dict(paper="white", ink="#111111", hair="#9A9A9A", land="#B5B5B5", foot="#8A8A8A", halo="white"),
    "dark": dict(paper="none", ink="#E6E6E6", hair="#5C5C5C", land="#555555", foot="#808080", halo="#111111"),
}
DPI = {"maps": 200, "out/maps": 800}
SEP = "  \N{MIDDLE DOT}  "
WIDTH_IN = 8.8
PATTERSON = "+proj=patterson +datum=WGS84"

font_manager.fontManager.addfont(FONT_FILE)
FONT = font_manager.FontProperties(fname=FONT_FILE).get_name()


def features(path):
    return json.loads(Path(path).read_text())["features"]


def track(belt):
    points = np.vstack(belt["geometry"]["coordinates"])
    return points[np.argsort(points[:, 0])].T


zones = features("out/zones.geojson")
belts = features("out/belts.geojson")
land = shapely.orient_polygons([shape(f["geometry"]) for f in features(LAND_FILE)])
props = [z["properties"] for z in zones]
rows = sorted({(p["qd_lat_south"], p["qd_lat_north"], p["belt_code"], p["sector_num"] is None) for p in props})
sectors = sorted({(p["sector_num"], p["lon_west"], p["lon_east"]) for p in props if p["sector_num"]})
tracks = {b["properties"]["qd_lat"]: track(b) for b in belts}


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


def land_outline(project):
    parts = shapely.get_parts(land)
    rings = [project(ring.coords) for part in parts for ring in [part.exterior, *part.interiors]]
    codes = [[MplPath.MOVETO] + [MplPath.LINETO] * (len(ring) - 2) + [MplPath.CLOSEPOLY] for ring in rings]
    return MplPath(np.concatenate(rings), np.concatenate(codes))


def world_map(proj, theme, side, top):
    colors = THEMES[theme]
    project = projection(proj)
    frame = border(project)
    (x0, y0), (x1, y1) = frame.min(axis=0), frame.max(axis=0)
    bottom = 0.32
    map_w = WIDTH_IN - 2 * side
    map_h = map_w * (y1 - y0) / (x1 - x0)
    height = map_h + top + bottom
    fig = Figure(figsize=(WIDTH_IN, height), facecolor=colors["paper"])
    ax = fig.add_axes((side / WIDTH_IN, bottom / height, map_w / WIDTH_IN, map_h / height))
    ax.set_xlim(x0, x1)
    ax.set_ylim(y0, y1)
    ax.set_axis_off()
    ax.add_patch(PathPatch(
        land_outline(project), facecolor="none", edgecolor=colors["land"], linewidth=0.3,
        hatch="......", hatch_linewidth=0.45,
    ))
    meridians = [
        project([(lon, lat) for lat in np.linspace(edge_lat(south, lon), edge_lat(north, lon), 50)])
        for south, north, _, cap in rows if not cap
        for _, lon, _ in sectors
    ]
    parallels = [project(part) for b in belts for part in b["geometry"]["coordinates"]]
    ax.add_collection(LineCollection(meridians, colors=colors["hair"], linewidths=0.35))
    ax.add_collection(LineCollection(parallels, colors=colors["ink"], linewidths=0.9, capstyle="round"))
    ax.plot(*frame.T, color=colors["ink"], linewidth=0.7, clip_on=False)
    release, epoch = props[0]["release_ver"], props[0]["igrf_epoch"]
    footer = SEP.join(["GOHFAR", f"IGRF Epoch {epoch:g}", f"Version {release}", "CC BY 4.0"])
    fig.text(
        side / WIDTH_IN, 0.13 / height, footer, fontsize=6.5, family=FONT, color=colors["foot"], va="center",
    )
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
    colors = THEMES[theme]
    renderer = FigureCanvasAgg(fig).get_renderer()
    style = dict(
        fontsize=7, family=FONT, color=colors["ink"], ha="center", va="center", rotation_mode="anchor",
        path_effects=[patheffects.withStroke(linewidth=1.8, foreground=colors["halo"])],
    )
    for z in zones:
        p = z["properties"]
        south, north = p["qd_lat_south"], p["qd_lat_north"]
        area = Polygon(project(z["geometry"]["coordinates"][0]))
        if p["sector_num"] is None:
            point = polylabel(area, tolerance=1000)
            ax.text(point.x, point.y, z["id"], **style)
            continue
        lons = (p["lon_west"] + p["lon_east"]) / 2 + np.array([-7.5, 0, 7.5])
        mid = project([(lon, (edge_lat(south, lon) + edge_lat(north, lon)) / 2) for lon in lons])
        label = ax.text(*mid[1], z["id"], **style)
        corners = ax.transData.inverted().transform(label.get_window_extent(renderer))
        if not area.contains(shapely.box(*corners.ravel())):
            dx, dy = mid[2] - mid[0]
            label.set_rotation(np.degrees(np.arctan2(dy, dx)))
    return fig


def save(fig, name, theme):
    canvas = FigureCanvasAgg(fig)
    for folder, dpi in DPI.items():
        fig.set_dpi(dpi)
        canvas.draw()
        pixels = np.asarray(canvas.buffer_rgba())
        gray = pixels[:, :, [0, 3]] if THEMES[theme]["paper"] == "none" else pixels[:, :, 0]
        Path(folder).mkdir(parents=True, exist_ok=True)
        Image.fromarray(gray).save(f"{folder}/{name}-{theme}.png")
    if theme == "light":
        fig.savefig(f"out/maps/{name}-light.pdf", metadata={"CreationDate": None})


for theme in THEMES:
    save(grid_map(PATTERSON, theme), "grid-patterson", theme)
    save(zones_map(PATTERSON, theme), "zones-patterson", theme)