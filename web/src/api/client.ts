import type {
  Address,
  AssistantAnswer,
  AssistantInfo,
  AssistantMessage,
  Districts,
  Forecast,
  ModelRun,
  Network,
  Outages,
  PlanRecommendation,
  PlanScenario,
  PlanSimulation,
  RepairWindow,
  Risk,
  Summary,
  Timeline
} from "./types";

async function get<T>(path: string): Promise<T> {
  const response = await fetch(path);
  if (!response.ok) {
    throw new Error(`${path}: ${response.status} ${response.statusText}`);
  }
  return (await response.json()) as T;
}

async function post<T>(path: string, body: unknown): Promise<T> {
  const response = await fetch(path, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(body)
  });
  if (!response.ok) {
    throw new Error(`${path}: ${response.status} ${response.statusText}`);
  }
  return (await response.json()) as T;
}

export const api = {
  summary: () => get<Summary>("/api/summary"),
  outages: () => get<Outages>("/api/outages"),
  timeline: () => get<Timeline>("/api/timeline"),
  districts: () => get<Districts>("/api/districts"),
  network: () => get<Network>("/api/network"),
  risk: () => get<Risk>("/api/risk"),
  models: () => get<ModelRun[]>("/api/models"),
  recommendations: (budgetKm: number) =>
    get<PlanRecommendation>(`/api/recommendations?budget_km=${budgetKm}`),
  simulate: (scenario: PlanScenario) => post<PlanSimulation>("/api/scenarios", scenario),
  forecast: () => get<Forecast>("/api/forecast"),
  repairWindows: (hours: number, district: string | null) =>
    get<RepairWindow[]>(
      `/api/repair-windows?hours=${hours}${district ? `&district=${encodeURIComponent(district)}` : ""}`
    ),
  addresses: (query: string) => get<Address[]>(`/api/addresses?q=${encodeURIComponent(query)}`),
  assistant: () => get<AssistantInfo>("/api/assistant"),
  ask: (messages: AssistantMessage[]) => post<AssistantAnswer>("/api/assistant", { messages })
};

// CSV reports of the Twin API (ФИ10); the GET ones
// are plain links, the scenario is posted.
export const exports = {
  outages: "/api/export/outages.csv",
  forecast: "/api/export/forecast.csv",
  recommendations: (budgetKm: number) => `/api/export/recommendations.csv?budget_km=${budgetKm}`
};

export async function downloadScenario(scenario: PlanScenario): Promise<void> {
  const response = await fetch("/api/export/scenario.csv", {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(scenario)
  });
  if (!response.ok) {
    throw new Error(`scenario.csv: ${response.status} ${response.statusText}`);
  }
  const name = /filename="([^"]+)"/.exec(response.headers.get("Content-Disposition") ?? "")?.[1];
  const link = document.createElement("a");
  link.href = URL.createObjectURL(await response.blob());
  link.download = name ?? "scenario.csv";
  link.click();
  URL.revokeObjectURL(link.href);
}
