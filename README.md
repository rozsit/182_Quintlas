<p align="center">
  <img src="resources/icons/quintlas.png" width="120" alt="Quintlas icon">
</p>

<h1 align="center">Quintlas</h1>

<p align="center">
  A free geography quiz: a country lights up on the map,<br>
  and you answer five questions about it.
</p>

<p align="center">
  <img alt="Version" src="https://img.shields.io/badge/version-1.0.0-22A268">
  <img alt="License" src="https://img.shields.io/badge/license-GPL--3.0-blue">
  <img alt="Python" src="https://img.shields.io/badge/python-3.15-3776AB">
  <img alt="Platforms" src="https://img.shields.io/badge/platforms-Windows%20%7C%20macOS-lightgrey">
</p>

![A question about the flag of Hungary](docs/screenshots/question.png)

Name, capital, flag, currency and population: five questions about each of 207 countries
and territories. Quintlas is a tribute to the geography quizzes of the Commodore 64.

| Main menu | End of the game |
|---|---|
| ![Main menu](docs/screenshots/menu.png) | ![Result with the colored map](docs/screenshots/result.png) |

## How to play

- Choose the whole world or a continent. Every country comes once, in random order.
- Click the right one of three cards within 20 seconds. A right answer is worth 50 points,
  a quick one up to 50 more, and all five right answers of a country another 100.
- A wrong answer or running out of time costs one of your three lives. Five perfect countries
  in a row give a life back.
- The game is saved after every step, up to five games can wait to be continued. A finished
  game moves to the high scores.

## Installation

### Windows

1. Download `Quintlas-1.0.0-setup.exe` from the [Releases](../../releases) page.
2. Run it. No administrator rights are needed.

> The installer is not digitally signed, so Windows SmartScreen may show
> *"Windows protected your PC"*. Click **More info → Run anyway**.

### macOS

There is no ready-made package, but the game runs from source, see below.

## Running from source

Requirements: [Miniconda](https://docs.conda.io/en/latest/miniconda.html) (or any Python 3.15).
On a Mac, macOS 14 or newer is needed.

```bash
git clone https://github.com/rozsit/182_Quintlas.git
cd 182_Quintlas
conda env create -f environment.yml
conda activate quintlas
python main.py
```

Settings, saved games and high scores are kept in `%LOCALAPPDATA%\Quintlas`
(macOS: `~/Library/Application Support/Quintlas`).

## Tests

```bash
pytest
```

## Building the installer

With [Inno Setup 6](https://jrsoftware.org/isdl.php) installed, on Windows:

```bash
python packaging/build.py
```

The results are `dist/Quintlas/Quintlas.exe` and
`dist/installer/Quintlas-<version>-setup.exe`.

## Country data

The game reads ready-made files from `resources`. To collect them again:

```bash
python scripts/build_data.py --refresh    # answers and flags
python scripts/build_maps.py              # map views
```

Manual corrections belong in `scripts/overrides.toml` (answers) and `scripts/views.toml`
(map framing). The scripts also write `countries.html` and `maps.html` to `scripts/preview`,
two pages for checking every place by eye. `python scripts/map_browser.py` opens the maps
in a window, where they can be zoomed and dragged.

The sound effects and the icon are made by `scripts/build_sounds.py` and
`scripts/build_icon.py`.

| Data | Source |
|---|---|
| Flags, most capitals | [flag-icons](https://github.com/lipis/flag-icons) (MIT) |
| Population | World Bank, World Development Indicators (CC BY 4.0), packaged by [DataHub](https://datahub.io/core/population) |
| Map | [Natural Earth](https://www.naturalearthdata.com) (public domain) |
| Currencies | Unicode CLDR through [Babel](https://babel.pocoo.org) |

### About the data

- **Places:** the 193 member states of the United Nations, Vatican City, Kosovo, Taiwan and
  11 well-known territories, 207 in total. Countries on two continents appear only once:
  Russia in Europe, Türkiye in Asia.
- **Borders** follow the United Nations: Crimea belongs to Ukraine, the Golan Heights to
  Syria, Somaliland to Somalia and Northern Cyprus to Cyprus. Western Sahara and Palestine
  are shown as separate areas, without questions.
- **Maps** show the mainland and the nearby islands. Faraway parts, such as French Guiana
  or Alaska, do not affect the framing. Tiny countries are marked with a circle.
- **Capitals:** where a country has several, a second, former or disputed capital is never
  offered as a wrong answer (for example Cape Town, La Paz or Tel Aviv). Burundi's answer is
  Gitega (since 2019), Equatorial Guinea's is Ciudad de la Paz (since January 2026).
  Nauru has no official capital, the answer is Yaren, the seat of its government.
- **Currencies** are shortened, because "Peruvian Sol" would give the country away and "Sol"
  does not. The Boliviano is the only exception. Where two currencies are legal, the
  country's own one is the right answer.
- **Population** is the latest estimate of the World Bank. Taiwan (Ministry of the Interior)
  and Vatican City are missing there and were added by hand.
- **Flags** that are almost identical, such as Romania and Chad, never appear in the same
  question.

## Project structure

```
main.py             entry point
src/quintlas/
  core/             rules, questions, scoring; works without any window
  data/             loading the countries and the maps
  config/           settings, saved games, high scores
  gui/              PySide6 screens, widgets, dialogs, themes
resources/          prepared data, maps, flags, sounds, icons
scripts/            tools that make the files in resources
packaging/          PyInstaller spec, Inno Setup script, build script
tests/              pytest suite
```

## License

Quintlas is free software under the [GNU General Public License v3.0](LICENSE)
(GPL-3.0-or-later).

## Author

Tamás Rózsahegyi ([rozsit](https://github.com/rozsit))
