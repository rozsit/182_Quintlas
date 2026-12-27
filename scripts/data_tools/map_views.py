"""Prepares the map view of every country: framing, neighbours and markers."""

from dataclasses import dataclass

import numpy as np
import shapely
from shapely.geometry import MultiPolygon, Polygon, box
from shapely.geometry.base import BaseGeometry

from data_tools.projection import LocalProjection, distance_km
from data_tools.world_shapes import polygons

# the visible part is 1600 x 900 units around (0, 0); twice as much is saved,
# so the map can be dragged
VIEW_WIDTH, VIEW_HEIGHT = 1600, 900
ASPECT = VIEW_WIDTH / VIEW_HEIGHT
PRECISION = 10  # coordinates are saved as whole tenths of a unit
SIMPLIFY = 0.4
MIN_AREA = 0.8  # smaller neighbouring islands would not be visible

MIN_WIDTH_KM, MAX_WIDTH_KM = 1000, 6000
MIN_LAND_SHARE = 0.10  # this much of the view must be other countries
ISLAND_LINK_KM = 400  # islands closer than this belong to the mainland
NEEDS_CIRCLE = 75  # a country with no part bigger than this is hard to notice
NEEDS_DOT = 14  # a part smaller than this gets a dot


@dataclass(frozen=True, slots=True)
class Part:
    """One polygon of a country with a circle around it for quick filtering."""

    code: str
    shape: Polygon
    coarse: Polygon
    lon: float
    lat: float
    radius_km: float


class MapViewBuilder:
    def __init__(self, world: dict[str, BaseGeometry], settings: dict[str, dict]) -> None:
        self._settings = settings
        self._parts = [self._make_part(code, polygon)
                       for code, shape in world.items() for polygon in polygons(shape)]
        self._centers = np.array([(part.lon, part.lat) for part in self._parts])
        self._radii = np.array([part.radius_km for part in self._parts])

    @staticmethod
    def _make_part(code: str, polygon: Polygon) -> Part:
        center = polygon.centroid
        points = shapely.get_coordinates(polygon)
        radius = distance_km(center.x, center.y, points[:, 0], points[:, 1]).max()
        # extra points keep long straight borders curved on the map
        return Part(code, polygon.segmentize(0.5), polygon.simplify(0.05),
                    center.x, center.y, float(radius))

    def build(self, code: str) -> dict:
        settings = self._settings.get(code, {})
        projection, focus = self._focus(code, settings)
        width = settings.get("width_km") or self._view_width(code, projection, focus)
        return self._export(code, projection, focus, width)

    def nearest_places(self, places: list[str], count: int) -> dict[str, list[str]]:
        """The closest places of each place, measured between the framed shapes."""
        framed = {}
        for code in places:
            projection, focus = self._focus(code, self._settings.get(code, {}))
            framed[code] = projection, shapely.transform(
                focus.simplify(3), projection.unproject)
        centers = np.array([projection.to_degrees(0, 0) for projection, _ in framed.values()])

        nearest = {}
        for code, (projection, _) in framed.items():
            shapes = [projection.project(degrees) for _, degrees in framed.values()]
            distances = shapely.distance(shapes[places.index(code)], shapes)
            # the projection is not usable on the far side of the Earth
            too_far = distance_km(*projection.to_degrees(0, 0),
                                  centers[:, 0], centers[:, 1]) > 12_000
            distances = np.where(too_far, np.inf, distances)
            ordered = [places[i] for i in np.argsort(distances, kind="stable")]
            nearest[code] = [other for other in ordered if other != code][:count]
        return nearest

    def _focus(self, code: str, settings: dict) -> tuple[LocalProjection, BaseGeometry]:
        """The mainland and the islands near it; faraway territories are left out."""
        own = [part for part in self._parts if part.code == code]
        if center := settings.get("center"):
            projection = LocalProjection(*center)
            radius = settings["radius_km"]
            near = [part.shape for part in own
                    if distance_km(*center, part.lon, part.lat) <= radius]
            return projection, projection.project(MultiPolygon(near))

        largest = max(own, key=lambda part: part.shape.area * np.cos(np.radians(part.lat)))
        projection = LocalProjection(largest.lon, largest.lat)
        shapes = [projection.project(part.shape) for part in own]
        chosen = self._near_mainland(shapes)
        left, top, right, bottom = shapely.total_bounds([shapes[i] for i in chosen])
        centered = LocalProjection(*projection.to_degrees((left + right) / 2, (top + bottom) / 2))
        return centered, centered.project(MultiPolygon([own[i].shape for i in chosen]))

    @staticmethod
    def _near_mainland(shapes: list[BaseGeometry]) -> list[int]:
        areas = shapely.area(shapes)
        largest = areas.max()
        # tiny islets must not widen the view of a big country
        candidates = [i for i, area in enumerate(areas) if largest < 5000 or area > largest / 500]
        chosen = {i for i in candidates if areas[i] >= 0.3 * largest}
        tree = shapely.STRtree([shapes[i] for i in candidates])
        waiting = list(chosen)
        while waiting:
            nearby = tree.query(shapes[waiting.pop()], predicate="dwithin",
                                distance=ISLAND_LINK_KM)
            for index in (candidates[n] for n in nearby):
                if index not in chosen:
                    chosen.add(index)
                    waiting.append(index)
        return sorted(chosen)

    def _view_width(self, code: str, projection: LocalProjection, focus: BaseGeometry) -> float:
        left, top, right, bottom = focus.bounds
        size = max(right - left, (bottom - top) * ASPECT)
        # small countries need more surroundings than big ones
        margin = np.interp(size, (500, 1500, 5000), (2.4, 1.9, 1.3))
        width = max(size * margin, MIN_WIDTH_KM)

        others = [projection.project(part.coarse)
                  for part in self._parts_near(projection, MAX_WIDTH_KM)
                  if part.code != code]
        others = [shape for shape in others if shape.is_valid]
        while width < MAX_WIDTH_KM:
            frame = _frame(width)
            land = sum(shapely.area(shapely.intersection(others, frame)))
            if land >= MIN_LAND_SHARE * frame.area:
                break
            width *= 1.15
        return float(width)

    def _parts_near(self, projection: LocalProjection, distance: float) -> list[Part]:
        lon, lat = projection.to_degrees(0, 0)
        distances = distance_km(lon, lat, self._centers[:, 0], self._centers[:, 1])
        return [self._parts[i] for i in np.flatnonzero(distances - self._radii < distance)]

    def _export(self, code: str, projection: LocalProjection,
                focus: BaseGeometry, width: float) -> dict:
        scale = VIEW_WIDTH / width
        area = _frame(2 * VIEW_WIDTH)
        target, land = [], []
        for part in self._parts_near(projection, width * 1.2):
            shape = shapely.make_valid(projection.project(part.shape))
            shape = shapely.transform(shape, lambda xy: xy * scale)
            shape = shapely.intersection(shape, area).simplify(SIMPLIFY)
            is_target = part.code == code
            (target if is_target else land).extend(
                _to_rings(polygon) for polygon in polygons(shape)
                if is_target or polygon.area > MIN_AREA)

        focus = shapely.transform(focus, lambda xy: xy * scale)
        dots, circle = _markers(focus)
        return {"target": target, "land": land, "dots": dots, "circle": circle}


def _frame(width: float) -> Polygon:
    height = width / ASPECT
    return box(-width / 2, -height / 2, width / 2, height / 2)


def _to_rings(polygon: Polygon) -> list[list[int]]:
    """The outline first, then the holes; each as x1, y1, x2, y2, ..."""
    return [np.rint(shapely.get_coordinates(ring) * PRECISION).astype(int).ravel().tolist()
            for ring in (polygon.exterior, *polygon.interiors)]


def _markers(focus: BaseGeometry) -> tuple[list[list[int]], list[int] | None]:
    """Dots for tiny islands and a circle around a tiny country."""
    parts = polygons(focus)
    sizes = [max(b[2] - b[0], b[3] - b[1]) for b in (part.bounds for part in parts)]
    if max(sizes) >= NEEDS_CIRCLE:
        return [], None

    left, top, right, bottom = focus.bounds
    dots: list[tuple[float, float]] = []
    tiny = [part for part, size in zip(parts, sizes) if size < NEEDS_DOT]
    for part in sorted(tiny, key=lambda part: -part.area):
        center = part.representative_point()
        # one dot is enough for islands that touch each other on the screen
        if all(np.hypot(center.x - x, center.y - y) > 9 for x, y in dots):
            dots.append((center.x, center.y))
    radius = float(np.hypot(right - left, bottom - top)) / 2 + 16
    circle = [(left + right) / 2, (top + bottom) / 2, radius]
    return ([[round(value * PRECISION) for value in dot] for dot in dots],
            [round(value * PRECISION) for value in circle])
