"""Prepare the map view of every country.

Run from the project root, inside the activated 'quintlas' environment:
    python scripts/build_maps.py          # all countries
    python scripts/build_maps.py HU FR    # only these, after changing views.toml
"""

import gzip
import json
import sys
import tomllib
from pathlib import Path

SCRIPTS = Path(__file__).resolve().parent
sys.path.insert(0, str(SCRIPTS.parent / "src"))

from data_tools.map_preview import write_preview  # noqa: E402
from data_tools.map_views import MapViewBuilder  # noqa: E402
from data_tools.sources import SourceData  # noqa: E402
from data_tools.world_map import build_world_map  # noqa: E402
from data_tools.world_shapes import load_world  # noqa: E402

MAPS_DIR = SCRIPTS.parent / "resources" / "maps"
NEARBY_FILE = SCRIPTS.parent / "resources" / "data" / "nearby.json"
NEARBY_COUNT = 24  # wrong answers are chosen from these


def write_map(name: str, data: dict) -> None:
    text = json.dumps(data, separators=(",", ":"))
    # a fixed time stamp keeps unchanged files identical for git
    (MAPS_DIR / f"{name}.json.gz").write_bytes(gzip.compress(text.encode("utf-8"), mtime=0))


def main(selected: list[str]) -> int:
    print("Loading the shapes and correcting the borders ...")
    world = load_world(SourceData(SCRIPTS / "cache"), SCRIPTS / "places.csv")
    settings = tomllib.loads((SCRIPTS / "views.toml").read_text(encoding="utf-8"))
    builder = MapViewBuilder(world, settings)

    places = sorted(code for code in world if not code.startswith("other-"))
    codes = [code.upper() for code in selected] or places
    if unknown := set(codes) - set(places):
        print(f"Unknown code: {', '.join(sorted(unknown))}")
        return 1

    print("Looking for the nearest countries ...")
    nearby = builder.nearest_places(places, NEARBY_COUNT)
    lines = ",\n".join(f"  {json.dumps(code)}: {json.dumps(others)}"
                       for code, others in nearby.items())
    NEARBY_FILE.write_text(f"{{\n{lines}\n}}\n", encoding="utf-8")

    MAPS_DIR.mkdir(parents=True, exist_ok=True)
    write_map("world", build_world_map(world))
    for number, code in enumerate(codes, start=1):
        print(f"\rMap {number} / {len(codes)}: {code}", end="", flush=True)
        write_map(code.lower(), builder.build(code))

    print("\nDrawing the check images ...")
    report = write_preview(codes, SCRIPTS / "preview")
    print(f"\n{len(codes)} maps are ready.\nMaps:   {MAPS_DIR}\nCheck:  {report}")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
