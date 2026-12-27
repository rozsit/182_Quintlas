"""The prepared map view of one country."""

import gzip
import json
from dataclasses import dataclass
from pathlib import Path

from quintlas.config.paths import resources_dir

# a polygon is a list of rings (outline, holes), a ring is x1, y1, x2, y2, ...
type Rings = list[list[float]]

PRECISION = 10  # the files hold whole tenths of a unit


@dataclass(frozen=True, slots=True)
class MapData:
    """Coordinates around (0, 0); the default view is 1600 x 900 units."""

    target: list[Rings]
    land: list[Rings]
    dots: list[tuple[float, float]]
    circle: tuple[float, float, float] | None  # x, y, radius

    @classmethod
    def load(cls, code: str, resources: Path | None = None) -> "MapData":
        raw = _read(code.lower(), resources)
        circle = raw["circle"]
        return cls(
            target=[_scale_rings(rings) for rings in raw["target"]],
            land=[_scale_rings(rings) for rings in raw["land"]],
            dots=[(x / PRECISION, y / PRECISION) for x, y in raw["dots"]],
            circle=tuple(value / PRECISION for value in circle) if circle else None,
        )


@dataclass(frozen=True, slots=True)
class WorldMapData:
    """Every country on one map, 1600 units wide around (0, 0)."""

    shapes: dict[str, list[Rings]]
    dots: dict[str, tuple[float, float]]  # countries that are too small to see

    @classmethod
    def load(cls, resources: Path | None = None) -> "WorldMapData":
        raw = _read("world", resources)
        return cls(
            shapes={code: [_scale_rings(rings) for rings in polygons]
                    for code, polygons in raw["shapes"].items()},
            dots={code: (x / PRECISION, y / PRECISION) for code, (x, y) in raw["dots"].items()},
        )


def _read(name: str, resources: Path | None) -> dict:
    path = (resources or resources_dir()) / "maps" / f"{name}.json.gz"
    return json.loads(gzip.decompress(path.read_bytes()))


def _scale_rings(rings: list[list[int]]) -> Rings:
    return [[value / PRECISION for value in ring] for ring in rings]
