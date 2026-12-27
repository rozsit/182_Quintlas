# Quintlas

A free world geography quiz for Windows and macOS. A country lights up on the map,
and you answer five questions about it: name, capital, flag, currency and population.

> **Status:** in development, not playable yet.

## Running from source

Requirements: [Miniconda](https://docs.conda.io/en/latest/miniconda.html) (or any Python 3.15).
On a Mac, macOS 14 or newer is needed.

```bash
conda env create -f environment.yml
conda activate quintlas
python main.py
```

## Tests

```bash
pytest
```

## Country data

The game reads ready-made files from `resources`. To collect them again:

```bash
python scripts/build_data.py --refresh
```

Manual corrections belong in `scripts/overrides.toml`. The script also writes
`scripts/preview/countries.html`, a page for checking every place by eye.

| Data | Source |
|---|---|
| Flags, most capitals | [flag-icons](https://github.com/lipis/flag-icons) (MIT) |
| Population | World Bank, World Development Indicators (CC BY 4.0), packaged by [DataHub](https://datahub.io/core/population) |
| Currencies | Unicode CLDR through [Babel](https://babel.pocoo.org) |

## License

Quintlas is free software under the [GNU General Public License v3.0](LICENSE)
(GPL-3.0-or-later).

## Author

Tamás Rózsahegyi ([rozsit](https://github.com/rozsit))
