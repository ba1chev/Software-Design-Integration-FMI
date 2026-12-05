import json
import time
from typing import Any
from dataclasses import asdict

import httpx
from ollama import Client, Message

from app.assistant.assistant_call import AssistantCall
from app.assistant.assistant_tools import AssistantTools
from app.assistant.assistant_input import AssistantInput
from app.assistant.assistant_output import AssistantOutput
from app.assistant.assistant_config import MAX_STEPS, OPTIONS, SYSTEM_PROMPT, TOOLS


class Assistant:
    """Answers questions about the twin with a local Ollama model and tool calling.
    The model asks for tools, the tools call the Twin API and their answers go back to
    the model until it writes the reply; after a few rounds it must answer, so a
    confused model cannot loop forever."""

    def __init__(self, client: Client, tools: AssistantTools, model: str) -> None:
        self._client = client
        self._tools = tools
        self._model = model

    def answer(self, input: AssistantInput) -> AssistantOutput:
        started = time.monotonic()
        messages: list[Any] = [{"role": "system", "content": SYSTEM_PROMPT}]
        messages += [asdict(message) for message in input.messages]
        calls: list[AssistantCall] = []

        for _ in range(MAX_STEPS):
            message = self._chat(messages, tools=True)
            if not message.tool_calls:
                return self._output(message.content, calls, started)

            messages.append(message)
            for tool_call in message.tool_calls:
                name = tool_call.function.name
                arguments = dict(tool_call.function.arguments or {})
                result, error = self._run(name, arguments)
                calls.append(AssistantCall(tool=name, arguments=arguments, error=error))
                messages.append({
                    "role": "tool", "tool_name": name,
                    "content": json.dumps(result, ensure_ascii=False, default=str)
                })

        # Out of rounds: the model answers with what
        # the tools have returned so far.
        message = self._chat(messages, tools=False)
        return self._output(message.content, calls, started)

    def _chat(self, messages: list[Any], tools: bool) -> Message:
        # Thinking is off: with the data in the tool
        # answers it only makes a laptop slower.
        response = self._client.chat(
            model=self._model, messages=messages, tools=TOOLS if tools else None,
            think=False, options=OPTIONS
        )
        return response.message

    def _run(self, name: str, arguments: dict[str, Any]) -> tuple[Any, str | None]:
        # A failed call goes back to the model as an
        # error it can explain, not as a crash.
        try:
            return self._tools.run(name, arguments), None
        except (TypeError, ValueError, httpx.HTTPError) as e:
            return {"error": str(e)}, str(e)

    def _output(self, answer: str | None, calls: list[AssistantCall],
            started: float) -> AssistantOutput:
        return AssistantOutput(
            answer=(answer or "").strip(), calls=calls, model=self._model,
            seconds=round(time.monotonic() - started, 1)
        )
