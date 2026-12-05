from pathlib import Path

# Root of the repository, the base
# of the paths below.
ROOT_DIR = Path(__file__).resolve().parent.parent

# Collected data, kept out of git because it
# grows with every poll of the sources.
DATA_DIR = ROOT_DIR / "data"

# Raw snapshots of the toplo.bg map, stored
# as published, before any harmonisation.
TOPLO_RAW_DIR = DATA_DIR / "raw" / "toplo"

# GeoJSON datasets downloaded once from the
# Sofiaplan open data API.
SOFIAPLAN_RAW_DIR = DATA_DIR / "raw" / "sofiaplan"

# Hourly weather responses of Open-Meteo,
# one file per download.
METEO_RAW_DIR = DATA_DIR / "raw" / "meteo"
