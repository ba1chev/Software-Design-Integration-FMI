import httpx
from ollama import Client
from botocore.config import Config

from app.config import get_settings
from app.assistant.assistant_config import TIMEOUT
from app.assistant import (
    AssistantBase, AssistantBedrock, AssistantOllama, AssistantTools
)


def build_assistant(api: httpx.Client) -> AssistantBase:
    # The provider is fixed at startup by the
    # settings; both share the same tools.
    settings = get_settings()
    tools = AssistantTools(api)
    if settings.assistant_provider == "bedrock":
        # Credentials and region as in the AWS CLI,
        # unless a profile or region is set here.
        config = Config(read_timeout=TIMEOUT, retries={"mode": "standard"})
        return AssistantBedrock(
            tools, settings.bedrock_model, settings.bedrock_fallback_model,
            settings.aws_profile or None, settings.aws_region or None, config
        )

    client = Client(host=settings.ollama_url, timeout=TIMEOUT)
    return AssistantOllama(client, tools, settings.ollama_model)


def build_api_client() -> httpx.Client:
    return httpx.Client(base_url=get_settings().api_url, timeout=30)
