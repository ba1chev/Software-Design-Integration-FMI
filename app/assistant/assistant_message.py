from typing import Literal
from dataclasses import dataclass


@dataclass(frozen=True)
class AssistantMessage:
    """One turn of the conversation as the web client sends it back with every
    question. The server keeps no chat state, so the whole history travels with the
    request, and only the user's and the assistant's visible text is part of it."""

    role: Literal["user", "assistant"]
    content: str
