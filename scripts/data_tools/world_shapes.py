"""Loads the country shapes and corrects the borders to follow the United Nations."""

import csv
import json
from pathlib import Path

import shapely
from shapely.geometry import MultiPolygon, shape
from shapely.geometry.base import BaseGeometry

from data_tools.sources import SourceData

# Natural Earth uses its own codes for these two
CODE_FIXES = {"KOS": "XKX", "SDS": "SSD"}

# areas that Natural Earth keeps separate, but belong to a place of the quiz
MERGE_INTO = {
    "SOL": "SOM",  # Somaliland
    "CYN": "CYP",  # Northern Cyprus
    "CNM": "CYP",  # the buffer zone of Cyprus
    "KAB": "KAZ",  # Baikonur, leased by Russia
    "USG": "CUB",  # Guantanamo Bay, leased by the United States
    "BRI": "BRA",
}

# disputed areas to move: name, present owner, new owner (None: neutral area)
MOVE_AREAS = (
    ("Crimea", "RUS", "UKR"),
    ("Golan Heights", "ISR", "SYR"),
    ("Morocco", "MAR", None),  # the western part of Western Sahara
)

# their two halves meet at the 180th meridian
CROSS_DATE_LINE = ("RUS", "FJI")


def load_world(source: SourceData, places_file: Path) -> dict[str, BaseGeometry]:
    """Shapes by two-letter code; areas that are not in the quiz keep a longer code."""
    shapes = {_code(feature): shape(feature["geometry"])
              for feature in json.loads(source.country_shapes())["features"]}

    for part, owner in MERGE_INTO.items():
        shapes[owner] = _join(shapes[owner], shapes.pop(part))
    _move_disputed_areas(shapes, source)
    # the source has thin cracks along the disputed Halayib Triangle
    shapes["EGY"] = shapes["EGY"].buffer(0.01).buffer(-0.01)
    for code in CROSS_DATE_LINE:
        shapes[code] = _join_at_date_line(shapes[code])

    with places_file.open(encoding="utf-8", newline="") as file:
        iso2_by_iso3 = {row["iso3"]: row["iso2"] for row in csv.DictReader(file)}
    if missing := iso2_by_iso3.keys() - shapes.keys():
        raise ValueError(f"No shape for: {', '.join(sorted(missing))}")
    return {iso2_by_iso3.get(code, f"other-{code}"): shape_ for code, shape_ in shapes.items()}


def _code(feature: dict) -> str:
    code = feature["properties"]["ADM0_A3"]
    return CODE_FIXES.get(code, code)


def _move_disputed_areas(shapes: dict[str, BaseGeometry], source: SourceData) -> None:
    areas = [(feature["properties"], shape(feature["geometry"]))
             for feature in json.loads(source.disputed_shapes())["features"]]
    for name, old_owner, new_owner in MOVE_AREAS:
        area = next(geometry for properties, geometry in areas
                    if properties["NAME_LONG"] == name and properties["TYPE"] != "Overlay")
        rest = polygons(shapes[old_owner].difference(area))
        # the borders do not match exactly, the thin leftovers move as well
        leftovers = [part for part in rest
                     if part.area < 0.005 and part.distance(area) < 0.001]
        shapes[old_owner] = MultiPolygon([part for part in rest if part not in leftovers])
        target = new_owner or "SAH"
        shapes[target] = _join(shapes[target], shapely.union_all([area, *leftovers]))


def _join(first: BaseGeometry, second: BaseGeometry) -> BaseGeometry:
    """Union that also closes the tiny gaps between neighbouring borders."""
    return shapely.union_all([first.buffer(0.001), second.buffer(0.001)]).buffer(-0.001)


def _join_at_date_line(geometry: BaseGeometry) -> BaseGeometry:
    parts = [shapely.transform(part, lambda xy: xy + [360, 0]) if part.bounds[0] < 0 else part
             for part in shapely.get_parts(geometry)]
    return shapely.union_all([part.buffer(0.0005) for part in parts])


def polygons(geometry: BaseGeometry) -> list:
    """The polygons of any shape, without leftover points and lines."""
    parts = shapely.get_parts(geometry) if geometry.geom_type != "Polygon" else [geometry]
    result = []
    for part in parts:
        if part.geom_type == "Polygon" and not part.is_empty:
            result.append(part)
        elif isinstance(part, MultiPolygon):
            result.extend(part.geoms)
    return result
