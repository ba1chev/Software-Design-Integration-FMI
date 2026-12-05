import json
import time
from typing import Any
from dataclasses import asdict

from anthropic import AnthropicBedrockMantle, BetaFallbackState
from anthropic.types.beta import BetaContentBlock, BetaMessage

from app.assistant.assistant_base import AssistantBase
from app.assistant.assistant_call import AssistantCall
from app.assistant.assistant_tools import AssistantTools
from app.assistant.assistant_input import AssistantInput
from app.assistant.assistant_output import AssistantOutput
from app.assistant.assistant_config import SYSTEM_PROMPT
from app.assistant.assistant_config import CLAUDE_TOOLS, FINAL_ROUND, REFUSAL_ANSWER
from app.assistant.assistant_config import CLAUDE_EFFORT, CLAUDE_MAX_TOKENS, MAX_STEPS


class AssistantBedrock(AssistantBase):
    """Assistant on Claude through Amazon Bedrock with the Messages API tool loop. The
    assistant turn goes back unchanged with its thinking and tool calls, the results
    of all calls of a turn go back in one user message, and a declined request is
    retried on the fallback model by the client middleware."""

    def __init__(self, client: AnthropicBedrockMantle, tools: AssistantTools,
            model: str) -> None:
        super().__init__(tools, "bedrock", model)
        self._client = client

    def answer(self, input: AssistantInput) -> AssistantOutput:
        started = time.monotonic()
        messages: list[Any] = [asdict(message) for message in input.messages]
        calls: list[AssistantCall] = []

        # One state per conversation keeps a fallback
        # model for the rest of the tool loop.
        with BetaFallbackState():
            for step in range(MAX_STEPS + 1):
                response = self._create(messages)
                if response.stop_reason == "refusal":
                    return self._output(REFUSAL_ANSWER, calls, started)

                uses = [block for block in response.content if block.type == "tool_use"]
                if step == MAX_STEPS or response.stop_reason != "tool_use" or not uses:
                    return self._output(self._text(response.content), calls, started)

                messages.append({"role": "assistant", "content": response.content})
                results: list[dict[str, Any]] = []
                for use in uses:
                    arguments = dict(use.input or {})
                    result, error = self._run(use.name, arguments)
                    calls.append(self._call(use.name, arguments, error))
                    results.append({
                        "type": "tool_result", "tool_use_id": use.id,
                        "content": json.dumps(result, ensure_ascii=False, default=str),
                        "is_error": error is not None
                    })
                if step == MAX_STEPS - 1:
                    results.append({"type": "text", "text": FINAL_ROUND})
                messages.append({"role": "user", "content": results})

        return self._output(None, calls, started)

    def _create(self, messages: list[Any]) -> BetaMessage:
        # The system prompt and the tools never change,
        # so they are cached across the rounds.
        return self._client.beta.messages.create(
            model=self._model, max_tokens=CLAUDE_MAX_TOKENS, system=SYSTEM_PROMPT,
            tools=CLAUDE_TOOLS, messages=messages,
            output_config={"effort": CLAUDE_EFFORT},
            cache_control={"type": "ephemeral"}
        )

    def _text(self, content: list[BetaContentBlock]) -> str:
        # Read by type: thinking and progress blocks
        # come before the text and are not shown.
        return "\n\n".join(block.text for block in content if block.type == "text")
