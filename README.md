# Цифров двойник на авариите в топлофикационната мрежа на София

Course project for "Проектиране и интегриране на софтуерни системи" (FMI, 2026/2027),
team 22. The homeworks are in [`docs/`](docs/), the prototype in `app/` and
`db/`.

## Quick start

```bash
python -m venv .venv && .venv/bin/pip install -r requirements.txt
cp .env.example .env
docker compose up -d                       # PostGIS :5433 and OGC API :5050
.venv/bin/python -m app.harmonise_job      # load all sources into PostGIS
.venv/bin/python -m app.main               # Twin API on :8000 (docs at /docs)
cd web && npm install && npm run dev       # map on http://localhost:5173
```

Collecting toplo.bg every 15 minutes (macOS):

```bash
scripts/launchd/install.sh                 # runs app.collect_job every 15 min
```

Every poll also loads the outages into PostGIS when the database is up, so the
twin stays within 15 minutes of the site (K5). `harmonise_job` downloads the static
Sofiaplan datasets once (`--refresh` downloads them again) and can be run any time;
every step upserts, so nothing is duplicated.

## Services

| Service | URL | What it serves |
|---|---|---|
| Web UI | http://localhost:5173 | Live map: outages, districts, network, KPI panel |
| Twin API | http://localhost:8000/docs | `/api/summary`, `/api/outages`, `/api/districts`, `/api/network` |
| OGC API – Features | http://localhost:5050 | Collections `outages`, `network`, `districts`, `addresses` (pygeoapi) |

The state of an outage comes from the `outage_status` view: `restored` when the last
poll no longer contains it, `published` before its start, `overdue` after the
announced restoration time, otherwise `active`. Residents on district heating are
estimated per building from the share of its dwellings heated by district heating
(census 2011).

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
