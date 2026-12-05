# Dataset endpoint of the Sofiaplan open data API,
# which returns the whole dataset as GeoJSON.
DATASET_URL = "https://api.sofiaplan.bg/datasets/{dataset_id}"

# Districts of Sofia (НАГ, 2017).
DISTRICTS_DATASET = 350
# Heating network of the 2009 master plan.
NETWORK_DATASET = 137
# Census addresses with population (НСИ, 2011),
# about 85 MB, hence the longer timeout.
ADDRESSES_DATASET = 218
