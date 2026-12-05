import httpx

from app.collect.collect_archive import CollectArchive
from app.collect.collect_toplo import CollectToploParser


def build_archive_collect(client: httpx.Client) -> CollectArchive:
    return CollectArchive(client, CollectToploParser())
