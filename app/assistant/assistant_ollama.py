import json
import time
from typing import Any
from dataclasses import asdict

from ollama import Client, Message

from app.assistant.assistant_base import AssistantBase
from app.assistant.assistant_call import AssistantCall
from app.assistant.assistant_tools import AssistantTools
from app.assistant.assistant_input import AssistantInput
from app.assistant.assistant_output import AssistantOutput
from app.assistant.assistant_config import MAX_STEPS, OPTIONS, SYSTEM_PROMPT, TOOLS


class AssistantOllama(AssistantBase):
    """Assistant on a local Ollama model with tool calling, the default that keeps all
    data on the machine. The model asks for tools, their answers go back as tool
    messages until it writes the reply, and after a few rounds it must answer, so a
    confused model cannot loop forever."""

    def __init__(self, client: Client, tools: AssistantTools, model: str) -> None:
        super().__init__(tools, "ollama", model)
        self._client = client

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
                calls.append(self._call(name, arguments, error))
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
