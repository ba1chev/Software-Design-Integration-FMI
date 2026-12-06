# Most rounds of tool calls before the model has
# to answer, so a confused model cannot loop.
MAX_STEPS = 5

# Rows a list tool returns; the model reads them
# all, so short lists keep the answers fast.
DEFAULT_LIMIT = 8
MAX_LIMIT = 20

# Seconds the model may take for one round on a
# laptop before the request is given up.
TIMEOUT = 180

# Low temperature: the answers repeat figures, so
# creativity is a risk rather than a feature.
OPTIONS = {"temperature": 0.2}

# Claude on Bedrock: low effort suits a chat whose
# figures come from the tools; the room for thinking
# and the reply keeps one call well under a minute.
CLAUDE_EFFORT = "low"
CLAUDE_MAX_TOKENS = 16000

# Stop reasons of the Converse API that mean the
# request was declined rather than answered.
DECLINED = ("content_filtered", "guardrail_intervened")

# Added to the tool results of the last allowed
# round, so the model answers instead of asking for
# more; the tools stay listed, because changing them
# would invalidate the earlier thinking blocks.
FINAL_ROUND = "Отговори сега с данните, които вече имаш, без нови справки."

# Shown when the model and its fallback decline.
REFUSAL_ANSWER = (
    "Моделът отказа да отговори на този въпрос. Опитайте да го зададете иначе."
)

SYSTEM_PROMPT = """\
Ти си асистентът на цифровия двойник на авариите в топлофикационната мрежа на \
София. Отговаряш на български, кратко и конкретно.

Правила:
- Всяко число и факт идва от инструментите. Ако инструментите не дават отговор, \
кажи го направо; не измисляй данни.
- Причината за риска е само факторът, който инструментът връща (main_factor); \
не добавяй догадки като възраст на тръбите или поддръжка.
- Преди отговор извикай нужните инструменти. За въпрос за риск ползвай get_risk, \
за подмяна recommend_replacements, за „какво ако“ simulate_scenario, за текущото \
състояние get_summary и list_outages, за конкретен адрес find_address, за броя \
аварии през следващите дни get_forecast, за кога да е планиран ремонт \
get_repair_windows.
- Не събирай и не смятай числа сам; цитирай готовите суми и стойности от \
инструментите (напр. by_district, avoided_k1_per_year).
- Пиши числата по български: интервал за хилядите и запетая за десетичните \
(3 225 м, 1,6).
- Казвай откъде е числото (напр. „по модела на риска“, „по симулацията“).
- Часовете от инструментите са местно време за София; казвай ги без часова зона.
- Рискът е за клетки 500 × 500 м; К1 е жители-часове без отопление.
- Ефектът на студа в симулацията е допускане, не е измерен; споменавай го, когато \
симулираш застудяване.
- Не променяш данни и не взимаш решения; само обясняваш и препоръчваш.
- Не показвай идентификатори на клетки и участъци, освен ако не са поискани.
"""

TOOLS = [
    {
        "type": "function",
        "function": {
            "name": "get_summary",
            "description": (
                "Current state of the twin: people without heating, outages by state "
                "and kind, freshness of the data and the temperature now."
            ),
            "parameters": {"type": "object", "properties": {}}
        }
    },
    {
        "type": "function",
        "function": {
            "name": "list_outages",
            "description": (
                "Outages on the toplo.bg map, the largest first by people on district "
                "heating. Filter by state and by a neighbourhood or street in the text."
            ),
            "parameters": {
                "type": "object",
                "properties": {
                    "state": {
                        "type": "string",
                        "enum": [
                            "current", "published", "active", "overdue", "restored"
                        ],
                        "description": "current = published, active and overdue"
                    },
                    "kind": {
                        "type": "string",
                        "enum": ["accident", "repairs", "supply_zone"],
                        "description": "accident, planned repairs or a supply zone"
                    },
                    "area": {
                        "type": "string",
                        "description": "neighbourhood or street, e.g. Младост 1"
                    },
                    "limit": {"type": "integer", "description": "rows, default 8"}
                }
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "get_districts",
            "description": (
                "The 24 districts of Sofia with their people on district heating and "
                "the people without heating now, the most affected first."
            ),
            "parameters": {"type": "object", "properties": {}}
        }
    },
    {
        "type": "function",
        "function": {
            "name": "get_risk",
            "description": (
                "Breakdown risk of the 500 m cells from the risk model: the riskiest "
                "cells with their district and the factors behind the score, and the "
                "districts ranked by their risky cells."
            ),
            "parameters": {
                "type": "object",
                "properties": {
                    "district": {
                        "type": "string",
                        "description": "only cells of this district, e.g. Младост"
                    },
                    "limit": {"type": "integer", "description": "cells, default 8"}
                }
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "recommend_replacements",
            "description": (
                "Pipe pieces to replace within a budget in km that avoid the most "
                "resident-hours without heating (K1), compared with replacing the "
                "pipes under the oldest buildings for the same km."
            ),
            "parameters": {
                "type": "object",
                "properties": {
                    "budget_km": {"type": "number", "description": "0.5 to 50 km"}
                },
                "required": ["budget_km"]
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "simulate_scenario",
            "description": (
                "What-if Monte Carlo simulation against the base: accidents and "
                "resident-hours without heating (K1) over a horizon, optionally with "
                "a cold snap and with the recommended replacement of a budget."
            ),
            "parameters": {
                "type": "object",
                "properties": {
                    "temperature": {
                        "type": "number",
                        "description": "daily mean in °C of a cold snap, -25 to 15"
                    },
                    "horizon_days": {
                        "type": "integer", "description": "1 to 90, default 7"
                    },
                    "replacement_km": {
                        "type": "number",
                        "description": "replace the recommended pieces of this budget"
                    }
                }
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "get_model_quality",
            "description": (
                "How good the models are on held-out data: K3 of the risk model, the "
                "K1 backtest of the recommendations, K2 of the restoration times and "
                "K4 of the accident forecast, each against its baseline."
            ),
            "parameters": {"type": "object", "properties": {}}
        }
    },
    {
        "type": "function",
        "function": {
            "name": "find_address",
            "description": (
                "Looks up an address (street and number, or estate and block) and "
                "tells whether an outage covers it now, with the announced and the "
                "predicted restoration, and the risk of its area."
            ),
            "parameters": {
                "type": "object",
                "properties": {
                    "address": {
                        "type": "string",
                        "description": "e.g. ул. Беласица 5 or Младост 3 бл. 351"
                    }
                },
                "required": ["address"]
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "get_forecast",
            "description": (
                "Expected accidents on each of the next seven days from the recent "
                "level and the temperature forecast, with the band of the total."
            ),
            "parameters": {"type": "object", "properties": {}}
        }
    },
    {
        "type": "function",
        "function": {
            "name": "get_repair_windows",
            "description": (
                "Best working-hour slots of the next seven days for a planned repair: "
                "the mildest hours, with the outages already on the map at that time."
            ),
            "parameters": {
                "type": "object",
                "properties": {
                    "hours": {
                        "type": "integer", "description": "length in hours, default 8"
                    },
                    "district": {
                        "type": "string", "description": "district, e.g. Младост"
                    }
                }
            }
        }
    }
]

# The same tools in the shape of the Bedrock
# Converse API, which wraps every schema.
CONVERSE_TOOLS = [
    {
        "toolSpec": {
            "name": tool["function"]["name"],
            "description": tool["function"]["description"],
            "inputSchema": {"json": tool["function"]["parameters"]}
        }
    }
    for tool in TOOLS
]
