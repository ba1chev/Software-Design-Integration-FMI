import httpx

from app.collect.collect_toplo import CollectToplo, CollectToploParser
from app.collect.collect_toplo.collect_toplo_config import USER_AGENT


def build_toplo_collect(client: httpx.Client) -> CollectToplo:
    return CollectToplo(client, CollectToploParser())


def build_toplo_client() -> httpx.Client:
    return httpx.Client(headers={"User-Agent": USER_AGENT}, follow_redirects=True)
