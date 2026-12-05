import type { Districts, Network, Outages, Summary } from "./types";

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
  network: () => get<Network>("/api/network")
};
