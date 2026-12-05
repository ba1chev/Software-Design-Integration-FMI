import type { Districts, ModelRun, Network, Outages, Risk, Summary } from "./types";

async function get<T>(path: string): Promise<T> {
  const response = await fetch(path);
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
  models: () => get<ModelRun[]>("/api/models")
};
