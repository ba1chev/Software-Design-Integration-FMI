import httpx
from ollama import Client
from anthropic import AnthropicBedrockMantle, BetaRefusalFallbackMiddleware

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
        client = AnthropicBedrockMantle(
            aws_region=settings.aws_region or None,
            aws_profile=settings.aws_profile or None,
            timeout=TIMEOUT,
            middleware=[BetaRefusalFallbackMiddleware(
                [{"model": settings.bedrock_fallback_model}]
            )]
        )
        return AssistantBedrock(client, tools, settings.bedrock_model)

    client = Client(host=settings.ollama_url, timeout=TIMEOUT)
    return AssistantOllama(client, tools, settings.ollama_model)


def build_api_client() -> httpx.Client:
    return httpx.Client(base_url=get_settings().api_url, timeout=30)
