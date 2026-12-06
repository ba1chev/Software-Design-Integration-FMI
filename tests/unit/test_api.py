import pytest
from fastapi.testclient import TestClient

from app.main import app
from app.routers import assistant as assistant_router
from app.routers import plan as plan_router
from app.routers import export as export_router
from app.routers import addresses as addresses_router
from app.routers import layers as layers_router
from app.assistant import AssistantOutput
from app.plan import PlanModel, PlanRecommender, PlanSimulator


@pytest.fixture
def client(monkeypatch):
    # Without the lifespan, so no database is
    # needed; every route gets a dummy session.
    for router in (plan_router, export_router, addresses_router, layers_router):
        app.dependency_overrides[router.database.get_session] = lambda: None
    yield TestClient(app)
    app.dependency_overrides.clear()


def test_health(client):
    assert client.get("/health").json() == {"status": "healthy"}


@pytest.mark.parametrize("budget", ["0", "-1", "51", "много"])
def test_recommendations_reject_a_budget_out_of_range(client, budget):
    response = client.get("/api/recommendations", params={"budget_km": budget})

    assert response.status_code == 422


@pytest.mark.parametrize("scenario", [
    {"temperature": -30},
    {"temperature": 20},
    {"horizon_days": 0},
    {"horizon_days": 91}
])
def test_scenarios_reject_assumptions_out_of_range(client, scenario):
    assert client.post("/api/scenarios", json=scenario).status_code == 422


def test_scenario_in_range_reaches_the_plan(client, monkeypatch, plan_data, impact):
    seen = []

    class FakePlan:
        def simulate(self, scenario):
            seen.append(scenario)
            return PlanSimulator(PlanModel()).simulate(plan_data, impact, scenario)

    monkeypatch.setattr(plan_router, "build_plan", lambda db: FakePlan())

    response = client.post(
        "/api/scenarios", json={"temperature": -10, "replaced": ["p1"]}
    )

    assert seen[0].temperature == -10 and seen[0].replaced == ("p1",)
    body = response.json()
    assert body["cold_multiplier"] == 1.5 and body["replaced_km"] == 0.6


def test_assistant_rejects_an_empty_or_too_long_conversation(client):
    message = {"role": "user", "content": "?"}

    assert client.post("/api/assistant", json={"messages": []}).status_code == 422
    too_long = {"messages": [message] * 21}
    assert client.post("/api/assistant", json=too_long).status_code == 422
    wrong_role = {"messages": [{"role": "system", "content": "?"}]}
    assert client.post("/api/assistant", json=wrong_role).status_code == 422


class FakeAssistant:
    def __init__(self, error: Exception | None = None) -> None:
        self._error = error

    def answer(self, input):
        if self._error:
            raise self._error
        return AssistantOutput(
            answer="Добре.", calls=[], provider="ollama", model="m", seconds=0.1
        )

    def describe(self):
        return {"provider": "ollama", "model": "m", "problem": None}


def test_assistant_answers_through_the_chosen_provider(client, monkeypatch):
    monkeypatch.setattr(assistant_router, "build_assistant", lambda api: FakeAssistant())

    response = client.post(
        "/api/assistant", json={"messages": [{"role": "user", "content": "Здравей"}]}
    )

    assert response.status_code == 200 and response.json()["answer"] == "Добре."
    assert client.get("/api/assistant").json()["provider"] == "ollama"


def test_assistant_reports_an_unreachable_model_as_503(client, monkeypatch):
    import httpx

    error = httpx.ConnectError("refused")
    monkeypatch.setattr(
        assistant_router, "build_assistant", lambda api: FakeAssistant(error)
    )

    response = client.post(
        "/api/assistant", json={"messages": [{"role": "user", "content": "?"}]}
    )

    assert response.status_code == 503


@pytest.mark.parametrize("params", [{}, {"q": "а"}, {"q": "Беласица", "limit": 50}])
def test_address_lookup_needs_a_query_of_two_letters(client, params):
    assert client.get("/api/addresses", params=params).status_code == 422


@pytest.mark.parametrize("hours", ["0", "11"])
def test_repair_windows_reject_a_length_out_of_range(client, hours):
    response = client.get("/api/repair-windows", params={"hours": hours})

    assert response.status_code == 422


def test_recommendations_export_as_a_csv_attachment(client, monkeypatch, plan_data,
        impact):
    class FakePlan:
        def recommend(self, budget_km):
            return PlanRecommender(PlanModel()).recommend(plan_data, impact, budget_km)

    monkeypatch.setattr(export_router, "build_plan", lambda db: FakePlan())

    response = client.get("/api/export/recommendations.csv", params={"budget_km": 1})

    assert response.headers["content-type"].startswith("text/csv")
    assert 'filename="recommendations-1km-' in response.headers["content-disposition"]
    lines = response.text.lstrip("\ufeff").splitlines()
    assert lines[0].startswith("plan,rank,id,district")
    assert any(line.startswith("recommended,1,") for line in lines)
    assert any(line.startswith("age,1,p1,Младост") for line in lines)


@pytest.mark.parametrize("days", [0, 31])
def test_timeline_rejects_a_window_out_of_range(client, days):
    assert client.get("/api/timeline", params={"days": days}).status_code == 422
