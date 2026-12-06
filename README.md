# Digital Twin of Breakdowns in the Sofia District Heating Network

Course project for "Проектиране и интегриране на софтуерни системи" (FMI, 2026/2027),
team 22. The homeworks are in [`docs/`](docs/), the prototype in `app/` and
`db/`.

## Quick start

The whole twin runs in Docker Desktop, set up by Terraform
([`deploy/terraform`](deploy/terraform/)):

```bash
cd deploy/terraform/environments/local/docker
terraform init && terraform apply          # PostGIS, OGC API, Twin API and the web UI
terraform apply -var assistant_provider=bedrock            # or: the assistant on Claude in Bedrock
docker exec heating-twin-app python -m app.harmonise_job   # load all sources into PostGIS
docker exec heating-twin-app python -m app.model_job       # train the risk model, score the cells
docker exec heating-twin-app python -m app.plan_job        # cut the network into pieces, K1 backtest
```

The map is then on http://127.0.0.1:8080. The assistant runs on Ollama on the host
by default; with `assistant_provider=bedrock` it runs on Claude in Bedrock with the
host's `~/.aws` (see [AI assistant](#ai-assistant-proof-of-concept)).

Collecting toplo.bg every 15 minutes (macOS) runs on the host, with the database
URL from Terraform in `.env`:

```bash
python -m venv .venv && .venv/bin/pip install -r requirements.txt
cp .env.example .env                       # then DATABASE_URL=$(terraform output -raw database_url)
scripts/launchd/install.sh                 # runs app.collect_job every 15 min
```

For development the API and the web UI also run on the host, against the database
in Docker: `docker stop heating-twin-app heating-twin-web`, then
`.venv/bin/python -m app.main` and `cd web && npm install && npm run dev` (map on
http://localhost:5173).

Every poll also loads the outages into PostGIS when the database is up, so the
twin stays within 15 minutes of the site (K5). `harmonise_job` downloads the static
Sofiaplan datasets once (`--refresh` downloads them again) and can be run any time;
every step upserts, so nothing is duplicated.

## Services

| Service | URL | What it serves |
|---|---|---|
| Web UI | http://localhost:8080 | Live map: outages, districts, network, KPI panel; scenarios and recommendations; AI assistant |
| Twin API | http://localhost:8000/docs | `/api/summary`, `/api/outages`, `/api/districts`, `/api/network`, `/api/risk`, `/api/models`, `/api/recommendations`, `POST /api/scenarios`, `POST /api/assistant` |
| OGC API – Features | http://localhost:5050 | Collections `outages`, `network`, `districts`, `addresses` (pygeoapi) |

The state of an outage comes from the `outage_status` view: `restored` when the last
poll no longer contains it, `published` before its start, `overdue` after the
announced restoration time, otherwise `active`. Residents on district heating are
estimated per building from the share of its dwellings heated by district heating
(census 2011).

## Risk model (K3)

The city is split into 500 m cells wherever there are dwellings on district heating
(611 cells). A LightGBM classifier predicts whether an accident starts in a cell in the
next quarter from the cell's history: recent accidents in the cell and in its eight
neighbours (decayed with a one-year half-life), recent repairs and the days since the
last accident. The history comes from the live collector and from about 1 000 records
recovered from Wayback Machine captures of the toplo.bg map (2021 onwards).

K3 is evaluated on the accidents after 01.09.2026, with a model trained only on the
periods before it: the share of those accidents that started in the riskiest 20 % of
the cells.

| Ranking | K3 |
|---|---|
| Model | 87 % |
| History only (decayed accidents in the cell and around it) | 89 % |
| Heated dwellings only | 48 % |
| Building age only | 13 % |

Census and network features (dwellings, building year, pipes) were tried on two
validation windows before the cutoff and made K3 worse, so the model uses the history
only. Every score comes with its tree SHAP values (`pred_contrib` of LightGBM), shown
on the map as the factors of a cell.

## Recommendations and what-if scenarios (K1)

The network is cut at the cell borders into pieces (631, of which those of at least
100 m are replacement units). The planning model turns the risk into expected
resident-hours without heating (K1):

- the risk model gives where accidents happen and the accidents of the last 90 days
  give how many (the archive misses many short accidents, so its level is too low);
- an accident costs the median people on district heating of a zone (capped by the
  people of the cell) times the median published duration (48 h);
- replacing pipe removes, in proportion to the replaced share of the cell's pipe,
  the share of accidents that lie within 100 m of a trunk pipe (48 %).

The recommendation is a 0-1 knapsack over the pieces within a budget in km, solved
exactly with OR-Tools. The what-if simulator runs 2 000 Monte Carlo draws of the
accidents per cell for a horizon, with the replaced pieces and an optional cold snap,
and reports the mean and the 10–90 % band of accidents and K1 next to the base. The
effect of the cold (+5 % accidents per degree of daily mean below 0 °C) is an explicit
assumption: the archive is too sparse to estimate it and the live data of January
will calibrate it.

K1 backtest: a plan made at 01.09.2026 from the risk model trained before it, scored
on the real resident-hours of the accidents after it (only accidents within 100 m of
the replaced pipe count as avoided).

| Budget | Recommendation | History only | Building age only |
|---|---|---|---|
| 5 km | 4.1 % | 2.0 % | 0.0 % |
| 10 km | 10.8 % | 5.8 % | 0.0 % |
| 20 km | 16.1 % | 14.6 % | 1.3 % |

## AI assistant (proof of concept)

A chat with tool calling in one of two modes, chosen at startup: by the Terraform
variable `assistant_provider` in Docker, or by `ASSISTANT_PROVIDER` on the host.

| Mode | Model | Client | When |
|---|---|---|---|
| `ollama` (default) | `qwen3:14b`, local | plain Ollama client | no data leaves the machine, no costs |
| `bedrock` | Claude Sonnet 5.5 (`eu.anthropic.claude-sonnet-5-5`) | boto3, Bedrock Converse API | faster and more reliable answers; AWS credentials and Bedrock access needed |

Both run the same tools, each a call to the public Twin API (summary, outages,
districts, risk, recommendations, scenarios, model quality), so the assistant never
reads the database and sees exactly what the map shows.

- The answer lists the calls it rests on; the assistant only reads and simulates,
  it changes nothing.
- Sums and shares are computed in the tools, because a small model adds numbers
  badly; the prompt makes it quote them and not guess causes beyond the factors the
  risk model returns.
- On Bedrock the credentials and region come from the same chain as the AWS CLI
  (`aws configure`, `aws sso login`, environment variables), or from
  `AWS_PROFILE`/`AWS_REGION`. Without them the chat says so and the rest of the
  twin works as usual.
- The model id is the EU inference profile, which keeps the requests in EU
  regions. A declined question (`content_filtered`, `guardrail_intervened`) is asked
  again from the start on Claude Sonnet 5 (`BEDROCK_FALLBACK_MODEL`).
- With Ollama an answer takes 10–45 s on a laptop (Apple Silicon, thinking off).

```bash
# Ollama mode (default); ollama serve must run on the host
ollama pull qwen3:14b
terraform apply                                       # in deploy/terraform/environments/local/docker

# Bedrock mode; the API container reads the host's ~/.aws (read-only)
aws configure                                         # once
terraform apply -var assistant_provider=bedrock       # optionally -var aws_profile=... -var aws_region=...

# The same on the host, without Docker for the API
ASSISTANT_PROVIDER=bedrock .venv/bin/python -m app.main
```

`terraform apply` without the variable switches back to Ollama; only the API
container is replaced, the data stays.

## Data flow

```
toplo.bg ──► collect_job (every 15 min) ──► data/raw/toplo/  ─┐
Sofiaplan ─┐                                                  ├─► harmonise_job ──► PostGIS
Open-Meteo ┤
Wayback ───┴─► harmonise_job (collect step) ──► data/raw/... ─┘
```

| Table | Source | Rows |
|---|---|---|
| `districts` | Sofiaplan 350, districts of Sofia | 24 |
| `network_segments` | Sofiaplan 137, heating network of the 2009 master plan | 286 |
| `addresses` | Sofiaplan 218, census addresses with residents (НСИ 2011) | 90 897 |
| `outages` | toplo.bg map, rebuilt from the collector snapshots | grows |
| `weather_hours` | Open-Meteo, 92 days back and 7 days ahead | ~2 400 |
| `risk_cells`, `risk_scores` | risk model, 500 m cells and their latest scores | 611 |
| `plan_pieces` | network segments cut at the cell borders | 631 |
| `model_runs` | every run of the models with its evaluation | grows |

## Tests

Unit tests cover the toplo.bg parser and collector, the timeline of the outages,
the risk features and K3, the planning model, the knapsack and the simulator, the
assistant tools and both tool loops with fake models, and the validation of the
API. Integration tests run the views, the upserts and the map layers on a real
PostGIS and are skipped without `TEST_DATABASE_URL`. CI
([`.github/workflows/ci.yaml`](.github/workflows/ci.yaml)) runs both, `ruff check`
and the build of the web UI on every push.

```bash
.venv/bin/pip install -r requirements-dev.txt
.venv/bin/python -m pytest                 # unit tests; integration tests are skipped
docker run --rm -d --name twin-test-db -p 127.0.0.1:5434:5432 \
  -e POSTGRES_USER=twin -e POSTGRES_PASSWORD=twin -e POSTGRES_DB=twin imresamu/postgis:17-3.5
TEST_DATABASE_URL=postgresql+psycopg://twin:twin@127.0.0.1:5434/twin .venv/bin/python -m pytest
```

## Code conventions

The code follows the conventions of the awsatlas project: one class per file, frozen
dataclasses for inputs and outputs, dependencies passed in and `build_*()` builders for
callers, absolute imports, and `ruff check` only (never `ruff format`).
