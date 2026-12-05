import type {
  AssistantAnswer,
  AssistantInfo,
  AssistantMessage,
  Districts,
  ModelRun,
  Network,
  Outages,
  PlanRecommendation,
  PlanScenario,
  PlanSimulation,
  Risk,
  Summary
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
  districts: () => get<Districts>("/api/districts"),
  network: () => get<Network>("/api/network"),
  risk: () => get<Risk>("/api/risk"),
  models: () => get<ModelRun[]>("/api/models"),
  recommendations: (budgetKm: number) =>
    get<PlanRecommendation>(`/api/recommendations?budget_km=${budgetKm}`),
  simulate: (scenario: PlanScenario) => post<PlanSimulation>("/api/scenarios", scenario),
  assistant: () => get<AssistantInfo>("/api/assistant"),
  ask: (messages: AssistantMessage[]) => post<AssistantAnswer>("/api/assistant", { messages })
};
