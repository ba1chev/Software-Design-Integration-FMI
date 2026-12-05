import httpx

from app.collect.collect_config import USER_AGENT


# One client is shared by the collectors of a
# run; each request sets its own timeout.
def build_http_client() -> httpx.Client:
    return httpx.Client(headers={"User-Agent": USER_AGENT}, follow_redirects=True)
