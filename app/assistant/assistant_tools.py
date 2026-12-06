from typing import Any
from datetime import datetime
from zoneinfo import ZoneInfo
from collections import defaultdict

import httpx

from app.plan.plan_config import TIMEZONE
from app.assistant.assistant_config import DEFAULT_LIMIT, MAX_LIMIT

# Plain words for the risk features, so the
# model can explain a cell without the code.
FACTORS = {
    "accidents_decayed": "скорошни аварии в клетката",
    "neighbour_accidents_decayed": "скорошни аварии в съседните клетки",
    "repairs_decayed": "скорошни ремонти",
    "days_since_accident": "дни от последната авария"
}

# Timestamps the tools hand over, which the API
# gives in UTC and the model reads as wall time.
TIMES = ("starts_at", "ends_at", "expected_until", "predicted_until")
LOCAL = ZoneInfo(TIMEZONE)

# Both kinds of supply zone are one kind for the
# model, which rarely needs the difference.
SUPPLY_ZONES = {
    "no_heat_supply_zone": "supply_zone",
    "disrupted_heat_supply_zone": "supply_zone"
}


class AssistantTools:
    """Tools of the assistant, each a call to the public Twin API with the answer cut
    down to what a language model needs. The assistant never touches the database, so
    it sees exactly what the map shows, and the compact answers keep a local model
    fast and less likely to misread long GeoJSON."""

    def __init__(self, client: httpx.Client) -> None:
        self._client = client

    def run(self, name: str, arguments: dict[str, Any]) -> Any:
        tools = {
            "get_summary": self.summary,
            "list_outages": self.outages,
            "get_districts": self.districts,
            "get_risk": self.risk,
            "recommend_replacements": self.recommend,
            "simulate_scenario": self.simulate,
            "get_model_quality": self.quality,
            "find_address": self.address,
            "get_forecast": self.forecast,
            "get_repair_windows": self.windows
        }
        if name not in tools:
            raise ValueError(f"unknown tool {name}")

        return tools[name](**arguments)

    def summary(self) -> Any:
        # Plain names: the residents of a zone include
        # people who do not use district heating.
        summary = self._get("/api/summary")
        return {
            "people_without_heating": summary["affected_heated_residents"],
            "all_residents_in_outage_zones": summary["affected_residents"],
            "buildings_in_outage_zones": summary["affected_buildings"],
            "current_outages_by_kind": summary["current_outages_by_kind"],
            "outages_by_state": summary["outages_by_state"],
            "data_age_minutes": summary["freshness_minutes"],
            "temperature_now_c": summary["temperature_now_c"],
            "temperature_min_24h_c": summary["temperature_min_24h_c"]
        }

    def outages(self, state: str = "current", kind: str | None = None,
            area: str | None = None, limit: int = DEFAULT_LIMIT) -> Any:
        params = {} if state == "current" else {"state": state}
        features = self._get("/api/outages", params)["features"]
        rows = [feature["properties"] for feature in features]
        if kind:
            rows = [
                row for row in rows
                if SUPPLY_ZONES.get(row["kind"], row["kind"]) == kind
            ]
        if area:
            needle = area.lower()
            rows = [
                row for row in rows
                if needle in " ".join(
                    str(row.get(key) or "") for key in ("region", "name", "addresses")
                ).lower()
            ]
        rows.sort(key=lambda row: row["heated_residents"] or 0, reverse=True)
        keys = (
            "kind", "state", "region", "name", "heated_residents", "starts_at",
            "expected_until"
        )
        return {
            "count": len(rows),
            "outages": [
                self._local({key: row.get(key) for key in keys})
                for row in rows[:self._limit(limit)]
            ]
        }

    def districts(self) -> Any:
        features = self._get("/api/districts")["features"]
        rows = [feature["properties"] for feature in features]
        rows.sort(key=lambda row: row["affected_residents"], reverse=True)
        return [
            {
                "district": row["name"],
                "heated_residents": round(row["heated_residents"]),
                "affected_residents": row["affected_residents"]
            }
            for row in rows
        ]

    def risk(self, district: str | None = None, limit: int = DEFAULT_LIMIT) -> Any:
        features = self._get("/api/risk")["features"]
        cells = [feature["properties"] for feature in features]
        by_district: dict[str, list[float]] = defaultdict(list)
        for cell in cells:
            by_district[cell.get("district") or "извън районите"].append(
                cell["percentile"]
            )
        if district:
            needle = district.lower()
            cells = [c for c in cells if needle in (c.get("district") or "").lower()]

        ranked = sorted(cells, key=lambda cell: cell["percentile"], reverse=True)
        districts = sorted(
            (
                {
                    "district": name,
                    "risky_cells": sum(p >= 80 for p in values),
                    "cells": len(values)
                }
                for name, values in by_district.items()
            ),
            key=lambda row: row["risky_cells"], reverse=True
        )
        return {
            "note": "percentile 0-100, the riskiest 20 % of cells have 80 or more",
            "cells": [self._cell(cell) for cell in ranked[:self._limit(limit)]],
            "districts_by_risky_cells": districts[:10]
        }

    def recommend(self, budget_km: float) -> Any:
        plan = self._get("/api/recommendations", {"budget_km": budget_km})
        # Sums are done here: a small model adds up
        # numbers badly, so it only quotes them.
        totals: dict[str, dict[str, float]] = defaultdict(
            lambda: {"pieces": 0, "length_m": 0, "avoided_k1_per_year": 0}
        )
        for piece in plan["recommended"]:
            total = totals[piece["district"] or "извън районите"]
            total["pieces"] += 1
            total["length_m"] += piece["length_m"]
            total["avoided_k1_per_year"] += piece["value"]
        districts = sorted(
            ({"district": name, **total} for name, total in totals.items()),
            key=lambda row: row["avoided_k1_per_year"], reverse=True
        )
        return {
            "budget_km": plan["budget_km"],
            "expected_k1_per_year": plan["base_k1"],
            "recommended_km": plan["recommended_km"],
            "avoided_k1_per_year": plan["avoided_recommended"],
            "age_rule_km": plan["age_km"],
            "age_rule_avoided_k1_per_year": plan["avoided_age"],
            "pieces_total": len(plan["recommended"]),
            "by_district": districts,
            "best_pieces": [
                {
                    "district": piece["district"],
                    "length_m": piece["length_m"],
                    "avoided_k1_per_year": piece["value"],
                    "risk_percentile": piece["percentile"],
                    "main_factor": self._factor(piece["factors"])
                }
                for piece in plan["recommended"][:5]
            ]
        }

    def simulate(self, temperature: float | None = None, horizon_days: int = 7,
            replacement_km: float | None = None) -> Any:
        replaced = []
        if replacement_km:
            plan = self._get("/api/recommendations", {"budget_km": replacement_km})
            replaced = [piece["id"] for piece in plan["recommended"]]
        scenario = {
            "replaced": replaced, "temperature": temperature,
            "horizon_days": horizon_days
        }
        response = self._client.post("/api/scenarios", json=scenario)
        response.raise_for_status()
        result = response.json()
        return {
            "horizon_days": horizon_days,
            "base": result["base"],
            "scenario": result["result"],
            "replaced_km": result["replaced_km"],
            "cold_multiplier": result["cold_multiplier"],
            "note": (
                "mean with the 10-90 % band (low, high); the cold effect is an "
                "assumption until the live data calibrates it"
            )
        }

    def quality(self) -> Any:
        runs = {run["model"]: run["metrics"] for run in self._get("/api/models")}
        risk, plan = runs.get("risk", {}), runs.get("plan", {})
        restoration, forecast = runs.get("restoration", {}), runs.get("forecast", {})
        return {
            "k3_risk": {
                "meaning": "share of new accidents in the riskiest 20 % of cells",
                "target": 0.5,
                "results": risk.get("k3"),
                "held_out_from": risk.get("cutoff"),
                "test_accidents": risk.get("test_accidents")
            },
            "k1_backtest": {
                "meaning": "share of real resident-hours a plan would have avoided",
                "results_by_budget_km": plan.get("budgets"),
                "held_out_from": plan.get("cutoff")
            },
            "k2_restoration": {
                "meaning": "error of the predicted restoration time vs the announced",
                "target": 0.2,
                "result": restoration.get("k2"),
                "evaluated_outages": restoration.get("evaluated"),
                "needed_outages": restoration.get("min_evaluated")
            },
            "k4_forecast": {
                "meaning": "error of the 7-day accident count vs the last 7 days",
                "target": 0.2,
                "result": forecast.get("k4"),
                "mae_model": forecast.get("mae_model"),
                "mae_naive": forecast.get("mae_naive"),
                "held_out_from": forecast.get("cutoff")
            }
        }

    def address(self, address: str) -> Any:
        found = self._get("/api/addresses", {"q": address, "limit": 5})
        keys = ("kind", "state", "starts_at", "expected_until", "predicted_until")
        return {
            "found": len(found),
            "addresses": [
                {
                    "address": f"{row['street']} {row['number'] or ''}".strip(),
                    "district": row["district"],
                    "people_on_district_heating": row["heated_residents"],
                    "outages_now": [
                        self._local({key: outage.get(key) for key in keys})
                        for outage in row["outages"]
                    ],
                    "risk_percentile": row["risk_percentile"]
                }
                for row in found
            ]
        }

    def forecast(self) -> Any:
        forecast = self._get("/api/forecast")
        return {
            "days": forecast["days"],
            "total": forecast["total"],
            "last_7_days": forecast["last_week"],
            "note": (
                "expected accidents per day from the last 90 days and the cold effect "
                "(an assumption); total with the 10-90 % band"
            )
        }

    def windows(self, hours: int = 8, district: str | None = None) -> Any:
        params = {"hours": hours} | ({"district": district} if district else {})
        windows = self._get("/api/repair-windows", params)
        return {
            "note": "ranked by degree-hours below 18 °C; fewer means less missed heat",
            "windows": [self._local(window) for window in windows]
        }

    def _cell(self, cell: dict[str, Any]) -> dict[str, Any]:
        features = cell.get("features") or {}
        return {
            "district": cell.get("district"),
            "percentile": cell["percentile"],
            "main_factor": self._factor(cell["factors"]),
            "residents": features.get("residents"),
            "built_year": features.get("built_year")
        }

    def _factor(self, factors: list[dict[str, Any]]) -> str | None:
        if not factors:
            return None

        top = factors[0]
        return FACTORS.get(top["feature"], top["feature"])

    def _limit(self, limit: int) -> int:
        return max(1, min(int(limit), MAX_LIMIT))

    def _local(self, row: dict[str, Any]) -> dict[str, Any]:
        # Sofia wall time with its offset, so an hour
        # is quoted as people see it on the clock.
        return {
            key: datetime.fromisoformat(value).astimezone(LOCAL).isoformat(timespec="minutes")
            if key in TIMES and isinstance(value, str) else value
            for key, value in row.items()
        }

    def _get(self, path: str, params: dict[str, Any] | None = None) -> Any:
        response = self._client.get(path, params=params)
        response.raise_for_status()
        return response.json()
