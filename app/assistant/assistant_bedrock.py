import json
import time
from typing import Any

import boto3
from botocore.config import Config
from botocore.client import BaseClient
from botocore.exceptions import ProfileNotFound

from app.assistant.assistant_base import AssistantBase
from app.assistant.assistant_call import AssistantCall
from app.assistant.assistant_tools import AssistantTools
from app.assistant.assistant_input import AssistantInput
from app.assistant.assistant_output import AssistantOutput
from app.assistant.assistant_config import DECLINED, SYSTEM_PROMPT
from app.assistant.assistant_config import CONVERSE_TOOLS, FINAL_ROUND, REFUSAL_ANSWER
from app.assistant.assistant_config import CLAUDE_EFFORT, CLAUDE_MAX_TOKENS, MAX_STEPS


class AssistantBedrock(AssistantBase):
    """Assistant on Claude in Amazon Bedrock through the Converse API of boto3. The
    assistant turn goes back unchanged with its reasoning and tool calls, the results
    of a turn go back in one user message, and a declined question is asked again
    from the start on the fallback model."""

    def __init__(self, tools: AssistantTools, model: str, fallback_model: str,
            profile: str | None, region: str | None, config: Config) -> None:
        super().__init__(tools, "bedrock", model)
        self._fallback_model = fallback_model
        self._profile = profile
        self._region = region
        self._config = config
        self._client: BaseClient | None = None

    def problem(self) -> str | None:
        # The credentials come from the same chain as
        # the AWS CLI: environment, ~/.aws, SSO.
        try:
            session = boto3.Session(
                profile_name=self._profile, region_name=self._region
            )
            credentials = session.get_credentials()
        except ProfileNotFound:
            return f"Няма AWS профил {self._profile}: проверете aws configure."
        if credentials is None:
            return "Няма AWS credentials: изпълнете aws configure (или aws sso login)."
        if session.region_name is None:
            return "Няма AWS регион: задайте го с aws configure или AWS_REGION."
        # Built here, as boto3 cannot build the client
        # without a region or a valid profile.
        if self._client is None:
            self._client = session.client("bedrock-runtime", config=self._config)
        return None

    def answer(self, input: AssistantInput) -> AssistantOutput:
        started = time.monotonic()
        if problem := self.problem():
            return self._output(problem, [], started)

        answer, calls = self._loop(input, self._model)
        # The fallback starts over without the first
        # model's reasoning, which it could not read.
        if answer is None:
            answer, more = self._loop(input, self._fallback_model)
            calls += more
        return self._output(answer or REFUSAL_ANSWER, calls, started)

    def _loop(self, input: AssistantInput,
            model: str) -> tuple[str | None, list[AssistantCall]]:
        messages: list[Any] = [
            {"role": message.role, "content": [{"text": message.content}]}
            for message in input.messages
        ]
        calls: list[AssistantCall] = []

        for step in range(MAX_STEPS + 1):
            response = self._converse(model, messages)
            if response["stopReason"] in DECLINED:
                return None, calls

            message = response["output"]["message"]
            uses = [
                block["toolUse"] for block in message["content"] if "toolUse" in block
            ]
            if step == MAX_STEPS or response["stopReason"] != "tool_use" or not uses:
                return self._text(message["content"]), calls

            messages.append(message)
            results: list[dict[str, Any]] = []
            for use in uses:
                arguments = dict(use.get("input") or {})
                result, error = self._run(use["name"], arguments)
                calls.append(self._call(use["name"], arguments, error))
                content = json.dumps(result, ensure_ascii=False, default=str)
                results.append({"toolResult": {
                    "toolUseId": use["toolUseId"], "content": [{"text": content}],
                    "status": "error" if error else "success"
                }})
            if step == MAX_STEPS - 1:
                results.append({"text": FINAL_ROUND})
            messages.append({"role": "user", "content": results})

        return None, calls

    def _converse(self, model: str, messages: list[Any]) -> dict[str, Any]:
        # Effort is a Claude setting that Converse has
        # no field for, so it travels in the body.
        assert self._client is not None, "problem() builds the client"
        return self._client.converse(
            modelId=model, system=[{"text": SYSTEM_PROMPT}], messages=messages,
            toolConfig={"tools": CONVERSE_TOOLS},
            inferenceConfig={"maxTokens": CLAUDE_MAX_TOKENS},
            additionalModelRequestFields={"output_config": {"effort": CLAUDE_EFFORT}}
        )

    def _text(self, content: list[dict[str, Any]]) -> str:
        # Read by type: reasoning blocks come before
        # the text and are not shown.
        return "\n\n".join(block["text"] for block in content if "text" in block)
