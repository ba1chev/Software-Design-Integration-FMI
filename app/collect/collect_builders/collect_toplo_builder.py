import httpx

from app.collect.collect_toplo import CollectToplo, CollectToploParser


def build_toplo_collect(client: httpx.Client) -> CollectToplo:
    return CollectToplo(client, CollectToploParser())
