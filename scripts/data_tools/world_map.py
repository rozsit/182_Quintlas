"""Prepares the map of the whole world for the results (Equal Earth projection)."""

import numpy as np
import shapely
from shapely.geometry.base import BaseGeometry

from data_tools.map_views import to_rings
from data_tools.world_shapes import polygons

WIDTH = 1600
SIMPLIFY = 0.35
MIN_AREA = 0.6
NEEDS_DOT = 7  # a country smaller than this is drawn as a dot

# the map is cut in the Bering Strait, so Russia stays in one piece
CENTER_LONGITUDE = 11
CUT = CENTER_LONGITUDE - 180
LEFT_OUT = ("other-ATA",)  # Antarctica

_A1, _A2, _A3, _A4 = 1.340264, -0.081106, 0.000893, 0.003796


def _equal_earth(degrees: np.ndarray) -> np.ndarray:
    lon = np.radians(degrees[:, 0] - CENTER_LONGITUDE)
    theta = np.arcsin(np.sqrt(3) / 2 * np.sin(np.radians(degrees[:, 1])))
    t2 = theta ** 2
    t6 = t2 ** 3
    slope = 9 * _A4 * t6 * t2 + 7 * _A3 * t6 + 3 * _A2 * t2 + _A1
    x = 2 * np.sqrt(3) * lon * np.cos(theta) / (3 * slope)
    y = theta * (_A4 * t6 * t2 + _A3 * t6 + _A2 * t2 + _A1)
    return np.column_stack((x, -y))


def build_world_map(world: dict[str, BaseGeometry]) -> dict:
    """Rings of every country, and a point for those that are too small to see."""
    edge = _equal_earth(np.array([[CENTER_LONGITUDE + 180, 0.0]]))[0, 0]
    scale = WIDTH / (2 * edge)
    shapes, dots = {}, {}
    for code, geometry in world.items():
        if code in LEFT_OUT:
            continue
        parts = [_project(part, scale) for part in polygons(geometry)]
        largest = max(parts, key=lambda part: part.area)
        left, top, right, bottom = largest.bounds
        visible = [part for part in parts if part.area > MIN_AREA]
        shapes[code] = [to_rings(piece) for part in visible
                        for piece in polygons(part.simplify(SIMPLIFY))]
        if max(right - left, bottom - top) < NEEDS_DOT and not code.startswith("other-"):
            center = largest.representative_point()
            dots[code] = [round(center.x * 10), round(center.y * 10)]
    return {"shapes": shapes, "dots": dots}


def _project(polygon: BaseGeometry, scale: float) -> BaseGeometry:
    if polygon.centroid.x < CUT:
        polygon = shapely.transform(polygon, lambda xy: xy + [360, 0])
    return shapely.transform(polygon.segmentize(1), lambda xy: _equal_earth(xy) * scale)
