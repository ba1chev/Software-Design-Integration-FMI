import httpx
import anthropic
from ollama import ResponseError
from fastapi import APIRouter, HTTPException

from app.config import get_settings
from app.assistant import AssistantInput, AssistantOutput
from app.assistant.assistant_builders import build_api_client, build_assistant

router = APIRouter()

# Errors that mean the model cannot be reached or
# used, as opposed to a bug in the twin.
UNAVAILABLE = (
    httpx.ConnectError, ResponseError, anthropic.APIConnectionError,
    anthropic.AuthenticationError, anthropic.PermissionDeniedError,
    anthropic.NotFoundError
)


@router.get("/assistant")
def assistant_info() -> dict[str, str]:
    """Provider and model of the AI assistant, chosen at startup."""
    settings = get_settings()
    if settings.assistant_provider == "bedrock":
        return {"provider": "bedrock", "model": settings.bedrock_model}
    return {"provider": "ollama", "model": settings.ollama_model}


@router.post("/assistant")
def assistant(input: AssistantInput) -> AssistantOutput:
    """Answer of the AI assistant to the last question of the conversation, with
    every call to the Twin API it made."""
    # The assistant reads the twin through the same
    # public API as the map, never the database.
    try:
        with build_api_client() as api:
            return build_assistant(api).answer(input)
    except UNAVAILABLE as e:
        raise HTTPException(503, f"the assistant model is not available: {e}") from e
