import httpx
from ollama import Client

from app.config import get_settings
from app.assistant import Assistant, AssistantTools
from app.assistant.assistant_config import TIMEOUT


def build_assistant(api: httpx.Client) -> Assistant:
    settings = get_settings()
    client = Client(host=settings.ollama_url, timeout=TIMEOUT)
    return Assistant(client, AssistantTools(api), settings.assistant_model)


def build_api_client() -> httpx.Client:
    return httpx.Client(base_url=get_settings().api_url, timeout=30)
