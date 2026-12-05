import httpx

from app.collect.collect_meteo import CollectMeteo


def build_meteo_collect(client: httpx.Client) -> CollectMeteo:
    return CollectMeteo(client)
