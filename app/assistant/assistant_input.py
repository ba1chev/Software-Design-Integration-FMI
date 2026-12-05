from typing import Annotated
from dataclasses import dataclass

from pydantic import Field

from app.assistant.assistant_message import AssistantMessage


@dataclass(frozen=True)
class AssistantInput:
    """Conversation the assistant answers, ending with the user's new question. The
    length is capped, so an old conversation cannot grow the prompt of the local model
    beyond what it handles quickly."""

    messages: Annotated[
        tuple[AssistantMessage, ...], Field(min_length=1, max_length=20)
    ]
