from dataclasses import dataclass

from app.assistant.assistant_call import AssistantCall


@dataclass(frozen=True)
class AssistantOutput:
    """Answer of the assistant with every tool call behind it, the model that wrote it
    and the time it took. A local model on a laptop is slow, so the time is reported
    to keep the expectations of the proof of concept honest."""

    answer: str
    calls: list[AssistantCall]
    model: str
    seconds: float
