from typing import Any
from dataclasses import dataclass


@dataclass(frozen=True)
class AssistantCall:
    """One tool call the assistant made while answering, with its arguments and the
    error when it failed. The calls are shown under the answer, so the user can see
    which data an answer rests on and check it on the map."""

    tool: str
    arguments: dict[str, Any]
    error: str | None = None
