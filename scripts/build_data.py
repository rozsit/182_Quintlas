"""Collect the country data and render the flags used by the game.

Run from the project root, inside the activated 'quintlas' environment:
    python scripts/build_data.py              # use the files downloaded earlier
    python scripts/build_data.py --refresh    # download everything again
"""

import argparse
import json
import shutil
import sys
from pathlib import Path

from data_tools.builder import CountryBuilder
from data_tools.checks import find_problems
from data_tools.flags import render_flag
from data_tools.report import write_report
from data_tools.sources import SourceData

SCRIPTS = Path(__file__).resolve().parent
RESOURCES = SCRIPTS.parent / "resources"
CACHE = SCRIPTS / "cache"
COUNTRIES_FILE = RESOURCES / "data" / "countries.json"
FLAGS_DIR = RESOURCES / "flags"
REPORT_FILE = SCRIPTS / "preview" / "countries.html"


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__,
                                     formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--refresh", action="store_true", help="download everything again")
    args = parser.parse_args()

    if args.refresh:
        shutil.rmtree(CACHE, ignore_errors=True)
    source = SourceData(CACHE)
    records = CountryBuilder(SCRIPTS / "places.csv", SCRIPTS / "overrides.toml", source).build()

    if problems := find_problems(records):
        print("\nThe data was not saved, please correct these first:")
        print("\n".join(f"  - {problem}" for problem in problems))
        return 1

    print(f"Rendering {len(records)} flags ...")
    FLAGS_DIR.mkdir(parents=True, exist_ok=True)
    for record in records:
        code = record["code"]
        render_flag(source.flag_svg(code), FLAGS_DIR / f"{code.lower()}.png")

    COUNTRIES_FILE.parent.mkdir(parents=True, exist_ok=True)
    COUNTRIES_FILE.write_text(json.dumps(records, ensure_ascii=False, indent=2) + "\n",
                              encoding="utf-8")
    write_report(records, FLAGS_DIR, REPORT_FILE)

    print(f"\n{len(records)} places are complete, nothing is missing.")
    print(f"Data:   {COUNTRIES_FILE}")
    print(f"Flags:  {FLAGS_DIR}")
    print(f"Check:  {REPORT_FILE}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
