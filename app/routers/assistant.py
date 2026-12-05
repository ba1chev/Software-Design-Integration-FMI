import httpx
from ollama import ResponseError
from fastapi import APIRouter, HTTPException
from botocore.exceptions import BotoCoreError, ClientError

from app.assistant import AssistantInput, AssistantOutput
from app.assistant.assistant_builders import build_api_client, build_assistant

router = APIRouter()

# AWS errors that mean no access to the model, as
# opposed to a bug in the twin.
ACCESS_ERRORS = {
    "AccessDeniedException", "UnrecognizedClientException", "ExpiredTokenException",
    "ResourceNotFoundException"
}


@router.get("/assistant")
def assistant_info() -> dict[str, str | None]:
    """Provider and model of the AI assistant, chosen at startup, and the reason it
    cannot answer (such as missing AWS credentials) when there is one."""
    with build_api_client() as api:
        return build_assistant(api).describe()


@router.post("/assistant")
def assistant(input: AssistantInput) -> AssistantOutput:
    """Answer of the AI assistant to the last question of the conversation, with
    every call to the Twin API it made."""
    # The assistant reads the twin through the same
    # public API as the map, never the database.
    try:
        with build_api_client() as api:
            return build_assistant(api).answer(input)
    except (httpx.ConnectError, ResponseError, BotoCoreError) as e:
        raise HTTPException(503, f"the assistant model is not available: {e}") from e
    except ClientError as e:
        if e.response["Error"]["Code"] not in ACCESS_ERRORS:
            raise
        raise HTTPException(503, f"no access to the model on Bedrock: {e}") from e
