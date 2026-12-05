import httpx
from ollama import ResponseError
from fastapi import APIRouter, HTTPException

from app.assistant import AssistantInput, AssistantOutput
from app.assistant.assistant_builders import build_api_client, build_assistant

router = APIRouter()


@router.post("/assistant")
def assistant(input: AssistantInput) -> AssistantOutput:
    """Answer of the AI assistant (local Ollama model) to the last question of the
    conversation, with every call to the Twin API it made."""
    # The assistant reads the twin through the same
    # public API as the map, never the database.
    try:
        with build_api_client() as api:
            return build_assistant(api).answer(input)
    except (httpx.ConnectError, ResponseError) as e:
        raise HTTPException(503, f"the local model is not available: {e}") from e
