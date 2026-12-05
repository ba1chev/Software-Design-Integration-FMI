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

# Captures of the toplo.bg map from the Wayback
# Machine, the only history from before the
# collector started, stored like the live polls.
TOPLO_ARCHIVE_RAW_DIR = DATA_DIR / "raw" / "toplo_archive"

# Every folder with toplo.bg polls, oldest
# source first; the outages are rebuilt from all.
TOPLO_RAW_DIRS = (TOPLO_ARCHIVE_RAW_DIR, TOPLO_RAW_DIR)

# Trained models, rebuilt by app.model_job.
MODELS_DIR = DATA_DIR / "models"
