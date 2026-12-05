import time
from typing import Any
from abc import ABC, abstractmethod

import httpx

from app.assistant.assistant_call import AssistantCall
from app.assistant.assistant_tools import AssistantTools
from app.assistant.assistant_input import AssistantInput
from app.assistant.assistant_output import AssistantOutput


class AssistantBase(ABC):
    """Common part of the assistant clients: the tools over the Twin API and the shape
    of the answer. Each provider runs its own tool calling loop, because Ollama and
    the Claude Messages API describe tools and their results differently, but both
    run the same tools and report the calls the same way."""

    def __init__(self, tools: AssistantTools, provider: str, model: str) -> None:
        self._tools = tools
        self._provider = provider
        self._model = model

    @abstractmethod
    def answer(self, input: AssistantInput) -> AssistantOutput:
        raise NotImplementedError("Must be implemented")

    def problem(self) -> str | None:
        # Why the assistant cannot answer, found
        # without calling the model; None if ready.
        return None

    def describe(self) -> dict[str, str | None]:
        return {
            "provider": self._provider, "model": self._model,
            "problem": self.problem()
        }

    def _run(self, name: str, arguments: dict[str, Any]) -> tuple[Any, str | None]:
        # A failed call goes back to the model as an
        # error it can explain, not as a crash.
        try:
            return self._tools.run(name, arguments), None
        except (TypeError, ValueError, httpx.HTTPError) as e:
            return {"error": str(e)}, str(e)

    def _call(self, name: str, arguments: dict[str, Any],
            error: str | None) -> AssistantCall:
        return AssistantCall(tool=name, arguments=arguments, error=error)

    def _output(self, answer: str | None, calls: list[AssistantCall],
            started: float) -> AssistantOutput:
        return AssistantOutput(
            answer=(answer or "").strip(), calls=calls, provider=self._provider,
            model=self._model, seconds=round(time.monotonic() - started, 1)
        )
