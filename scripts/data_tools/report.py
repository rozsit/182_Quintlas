"""Writes a web page with every place, to check the data by eye."""

from html import escape
from pathlib import Path

_STYLE = """
body { font-family: sans-serif; background: #15161c; color: #e7e8ec; margin: 24px; }
table { border-collapse: collapse; }
th { position: sticky; top: 0; background: #252833; }
th, td { padding: 6px 12px; text-align: left; border-bottom: 1px solid #2e3240; }
td.number { text-align: right; }
img { height: 42px; display: block; }
small { color: #9aa0ae; }
"""


def _with_note(value: str, note: str) -> str:
    return f"{escape(value)}<br><small>{escape(note)}</small>" if note else escape(value)


def _row(record: dict, flags_dir: Path) -> str:
    flag = (flags_dir / f"{record['code'].lower()}.png").resolve().as_uri()
    not_wrong = ", ".join(record["capital_not_wrong"])
    population = f"{record['population'] or 0:,} ({record['population_year']})"
    cells = (
        f'<img src="{flag}" alt="">',
        _with_note(record["name"], record["code"]),
        escape(record["continent"]),
        _with_note(record["capital"] or "MISSING", f"also: {not_wrong}" if not_wrong else ""),
        _with_note(record["currency"] or "MISSING", record["currency_full"] or ""),
    )
    return ("<tr>" + "".join(f"<td>{cell}</td>" for cell in cells)
            + f'<td class="number">{population}</td></tr>')


def write_report(records: list[dict], flags_dir: Path, target: Path) -> None:
    ordered = sorted(records, key=lambda record: (record["continent"], record["name"]))
    header = "".join(f"<th>{title}</th>" for title in
                     ("Flag", "Name", "Continent", "Capital", "Currency", "Population"))
    rows = "\n".join(_row(record, flags_dir) for record in ordered)
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_text(
        f'<!DOCTYPE html>\n<html lang="en"><head><meta charset="utf-8">'
        f"<title>Quintlas data check</title><style>{_STYLE}</style></head><body>\n"
        f"<h1>{len(records)} places</h1>\n<table><tr>{header}</tr>\n{rows}\n"
        f"</table></body></html>\n",
        encoding="utf-8",
    )
