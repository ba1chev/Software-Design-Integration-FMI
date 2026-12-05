from dataclasses import dataclass

from app.assistant.assistant_call import AssistantCall


@dataclass(frozen=True)
class AssistantOutput:
    """Answer of the assistant with every tool call behind it, the provider and model
    that wrote it and the time it took. The time is reported because a local model on
    a laptop is slow, which keeps the expectations of the proof of concept honest."""

    answer: str
    calls: list[AssistantCall]
    # "ollama" or "bedrock"
    provider: str
    model: str
    seconds: float
