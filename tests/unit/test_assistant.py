import json
from types import SimpleNamespace

import httpx
import pytest
from botocore.config import Config

from app.assistant import AssistantBedrock, AssistantInput, AssistantMessage
from app.assistant import AssistantOllama, AssistantTools
from app.assistant.assistant_config import MAX_STEPS, REFUSAL_ANSWER

OUTAGES = {"features": [
    {"properties": {
        "kind": "accident", "state": "active", "region": "Младост",
        "name": "бл. 1", "addresses": "", "heated_residents": 40
    }},
    {"properties": {
        "kind": "no_heat_supply_zone", "state": "active", "region": "Люлин",
        "name": "зона", "addresses": "ул. Беласица", "heated_residents": 900
    }}
]}

PLAN = {
    "budget_km": 1, "base_k1": 100, "recommended_km": 0.9, "avoided_recommended": 30,
    "age_km": 1.0, "avoided_age": 5,
    "recommended": [
        {"id": "p1", "district": "Младост", "length_m": 600, "value": 20,
         "percentile": 99, "factors": [{"feature": "accidents_decayed"}]},
        {"id": "p2", "district": "Младост", "length_m": 300, "value": 10,
         "percentile": 90, "factors": []}
    ]
}

ADDRESSES = [{
    "street": "УЛ.БЕЛАСИЦА", "number": "5", "district": "Люлин", "heated_residents": 40,
    "risk_percentile": 91.0, "outages": [{
        "id": "z1", "kind": "no_heat_supply_zone", "state": "active",
        "starts_at": "2026-12-06T06:00:00Z", "expected_until": "2026-12-06T18:00:00Z",
        "predicted_until": "2026-12-06T20:00:00Z"
    }]
}]


def api(seen: list[httpx.Request] | None = None) -> httpx.Client:
    def handler(request: httpx.Request) -> httpx.Response:
        if seen is not None:
            seen.append(request)
        if request.url.path == "/api/outages":
            return httpx.Response(200, json=OUTAGES)
        if request.url.path == "/api/recommendations":
            return httpx.Response(200, json=PLAN)
        if request.url.path == "/api/addresses":
            return httpx.Response(200, json=ADDRESSES)
        if request.url.path == "/api/repair-windows":
            return httpx.Response(200, json=[{
                "starts_at": "2026-12-09T08:00:00Z", "ends_at": "2026-12-09T16:00:00Z",
                "degree_hours": 10
            }])
        if request.url.path == "/api/scenarios":
            return httpx.Response(200, json={
                "base": {"k1": 1}, "result": {"k1": 2}, "replaced_km": 0.9,
                "cold_multiplier": 1.5
            })
        return httpx.Response(500)

    return httpx.Client(transport=httpx.MockTransport(handler), base_url="http://twin")


def question(text: str = "Колко аварии има?") -> AssistantInput:
    return AssistantInput(messages=(AssistantMessage(role="user", content=text),))


def test_outages_merge_the_supply_zones_and_filter_by_area():
    tools = AssistantTools(api())

    zones = tools.run("list_outages", {"kind": "supply_zone"})
    area = tools.run("list_outages", {"area": "беласица"})

    assert zones["count"] == 1 and zones["outages"][0]["region"] == "Люлин"
    assert area["count"] == 1
    # The largest outages come first.
    everything = tools.run("list_outages", {})
    assert [row["heated_residents"] for row in everything["outages"]] == [900, 40]


def test_recommendation_totals_are_computed_by_the_tool():
    result = AssistantTools(api()).run("recommend_replacements", {"budget_km": 1})

    assert result["by_district"] == [{
        "district": "Младост", "pieces": 2, "length_m": 900, "avoided_k1_per_year": 30
    }]
    assert result["best_pieces"][0]["main_factor"] == "скорошни аварии в клетката"


def test_simulation_replaces_the_recommended_pieces():
    seen: list[httpx.Request] = []

    result = AssistantTools(api(seen)).run(
        "simulate_scenario", {"temperature": -10, "replacement_km": 1}
    )

    body = json.loads(seen[-1].content)
    assert body == {"replaced": ["p1", "p2"], "temperature": -10, "horizon_days": 7}
    assert result["scenario"] == {"k1": 2}


def test_unknown_tools_are_rejected():
    with pytest.raises(ValueError):
        AssistantTools(api()).run("drop_tables", {})


def ollama_message(content: str = "", calls: list[tuple[str, dict]] = ()):
    tool_calls = [
        SimpleNamespace(function=SimpleNamespace(name=name, arguments=arguments))
        for name, arguments in calls
    ]
    return SimpleNamespace(content=content, tool_calls=tool_calls or None)


class FakeOllama:
    def __init__(self, messages: list) -> None:
        self._messages = list(messages)
        self.requests: list[dict] = []

    def chat(self, **request):
        self.requests.append(request)
        message = self._messages.pop(0) if self._messages else ollama_message("край")
        return SimpleNamespace(message=message)


def test_ollama_runs_the_tools_and_reports_every_call():
    client = FakeOllama([
        ollama_message(calls=[("list_outages", {"kind": "accident"}), ("bad", {})]),
        ollama_message("Има една авария.")
    ])

    output = AssistantOllama(client, AssistantTools(api()), "qwen3:14b").answer(
        question()
    )

    assert output.answer == "Има една авария." and output.provider == "ollama"
    assert [call.tool for call in output.calls] == ["list_outages", "bad"]
    assert output.calls[0].error is None and "unknown tool" in output.calls[1].error
    tool_answers = [m for m in client.requests[1]["messages"] if isinstance(m, dict)
        and m["role"] == "tool"]
    assert json.loads(tool_answers[0]["content"])["count"] == 1


def test_ollama_must_answer_after_the_last_round():
    looping = [ollama_message(calls=[("list_outages", {})])] * MAX_STEPS
    client = FakeOllama(looping + [ollama_message("Ето какво намерих.")])

    output = AssistantOllama(client, AssistantTools(api()), "qwen3:14b").answer(
        question()
    )

    assert output.answer == "Ето какво намерих."
    assert len(output.calls) == MAX_STEPS
    assert client.requests[-1]["tools"] is None


def converse(stop: str, content: list[dict]) -> dict:
    return {"stopReason": stop, "output": {"message": {
        "role": "assistant", "content": content
    }}}


class FakeConverse:
    def __init__(self, responses: dict[str, list[dict]]) -> None:
        self._responses = responses
        self.models: list[str] = []

    def converse(self, modelId: str, **request) -> dict:
        self.models.append(modelId)
        return self._responses[modelId].pop(0)


def bedrock(client: FakeConverse) -> AssistantBedrock:
    assistant = AssistantBedrock(
        AssistantTools(api()), "main", "fallback", None, "eu-central-1", Config()
    )
    assistant.problem = lambda: None
    assistant._client = client
    return assistant


def test_bedrock_sends_tool_results_back_and_returns_the_text():
    client = FakeConverse({"main": [
        converse("tool_use", [
            {"reasoningContent": {}},
            {"toolUse": {"toolUseId": "t1", "name": "list_outages", "input": {}}}
        ]),
        converse("end_turn", [{"reasoningContent": {}}, {"text": "Две аварии."}])
    ]})

    output = bedrock(client).answer(question())

    assert output.answer == "Две аварии." and output.provider == "bedrock"
    assert [call.tool for call in output.calls] == ["list_outages"]


def test_bedrock_asks_the_fallback_model_when_declined():
    client = FakeConverse({
        "main": [converse("content_filtered", [])],
        "fallback": [converse("end_turn", [{"text": "Отговор."}])]
    })

    output = bedrock(client).answer(question())

    assert client.models == ["main", "fallback"]
    assert output.answer == "Отговор."


def test_bedrock_says_so_when_both_models_decline():
    client = FakeConverse({
        "main": [converse("guardrail_intervened", [])],
        "fallback": [converse("content_filtered", [])]
    })

    assert bedrock(client).answer(question()).answer == REFUSAL_ANSWER.strip()


def test_bedrock_explains_missing_credentials(monkeypatch, tmp_path):
    for name in ("AWS_ACCESS_KEY_ID", "AWS_SECRET_ACCESS_KEY", "AWS_SESSION_TOKEN",
            "AWS_PROFILE", "AWS_REGION", "AWS_DEFAULT_REGION"):
        monkeypatch.delenv(name, raising=False)
    monkeypatch.setenv("AWS_CONFIG_FILE", str(tmp_path / "config"))
    monkeypatch.setenv("AWS_SHARED_CREDENTIALS_FILE", str(tmp_path / "credentials"))
    monkeypatch.setenv("AWS_EC2_METADATA_DISABLED", "true")
    assistant = AssistantBedrock(AssistantTools(api()), "m", "f", None, None, Config())

    assert "credentials" in assistant.describe()["problem"]

    monkeypatch.setenv("AWS_ACCESS_KEY_ID", "test")
    monkeypatch.setenv("AWS_SECRET_ACCESS_KEY", "test")
    assert "регион" in assistant.problem()

    # boto3 reads the region from AWS_DEFAULT_REGION;
    # the builder passes AWS_REGION in explicitly.
    monkeypatch.setenv("AWS_DEFAULT_REGION", "eu-central-1")
    assert assistant.problem() is None


def test_address_tool_says_whether_an_outage_covers_the_address():
    seen: list[httpx.Request] = []

    result = AssistantTools(api(seen)).run("find_address", {"address": "Беласица 5"})

    assert seen[-1].url.params["q"] == "Беласица 5"
    assert result["addresses"][0]["address"] == "УЛ.БЕЛАСИЦА 5"
    # The API speaks UTC; the model gets Sofia time.
    assert result["addresses"][0]["outages_now"][0]["predicted_until"] == "2026-12-06T22:00+02:00"


def test_repair_window_tool_passes_the_district_only_when_given():
    seen: list[httpx.Request] = []
    tools = AssistantTools(api(seen))

    tools.run("get_repair_windows", {"hours": 4})
    tools.run("get_repair_windows", {"district": "Младост"})

    assert dict(seen[0].url.params) == {"hours": "4"}
    assert dict(seen[1].url.params) == {"hours": "8", "district": "Младост"}


def test_repair_windows_reach_the_model_in_sofia_time():
    result = AssistantTools(api()).run("get_repair_windows", {})

    window = result["windows"][0]
    assert (window["starts_at"], window["ends_at"]) == ("2026-12-09T10:00+02:00", "2026-12-09T18:00+02:00")
    assert window["degree_hours"] == 10
