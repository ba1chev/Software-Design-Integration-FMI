# Цифров двойник на авариите в топлофикационната мрежа на София

Course project for "Проектиране и интегриране на софтуерни системи" (FMI, 2026/2027),
team 22. The homeworks are in [`homeworks/`](homeworks/), the prototype in `app/` and
`db/`.

## Quick start

```bash
python -m venv .venv && .venv/bin/pip install -r requirements.txt
cp .env.example .env
docker compose up -d                       # PostGIS on localhost:5433
.venv/bin/python -m app.harmonise_job      # load all sources into PostGIS
.venv/bin/python -m app.collect_job        # one poll of toplo.bg
scripts/launchd/install.sh                 # poll toplo.bg every 15 min (macOS)
```

`harmonise_job` downloads the static Sofiaplan datasets once (`--refresh` downloads
them again), fetches the weather and rebuilds the outages from all toplo.bg polls. It
can be run any time; every step upserts, so nothing is duplicated.

## Data flow

```
toplo.bg ──► collect_job (every 15 min) ──► data/raw/toplo/  ─┐
Sofiaplan ─┐                                                  ├─► harmonise_job ──► PostGIS
Open-Meteo ┴─► harmonise_job (collect step) ──► data/raw/... ─┘
```

| Table | Source | Rows |
|---|---|---|
| `districts` | Sofiaplan 350, districts of Sofia | 24 |
| `network_segments` | Sofiaplan 137, heating network of the 2009 master plan | 286 |
| `addresses` | Sofiaplan 218, census addresses with residents (НСИ 2011) | 90 897 |
| `outages` | toplo.bg map, rebuilt from the collector snapshots | grows |
| `weather_hours` | Open-Meteo, 92 days back and 7 days ahead | ~2 400 |

## Code conventions

The code follows the conventions of the awsatlas project: one class per file, frozen
dataclasses for inputs and outputs, dependencies passed in and `build_*()` builders for
callers, absolute imports, and `ruff check` only (never `ruff format`).
