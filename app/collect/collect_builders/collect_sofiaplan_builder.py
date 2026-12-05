import httpx

from app.collect.collect_sofiaplan import CollectSofiaplan


def build_sofiaplan_collect(client: httpx.Client) -> CollectSofiaplan:
    return CollectSofiaplan(client)
