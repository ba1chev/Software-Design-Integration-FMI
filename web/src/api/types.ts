import type { FeatureCollection, MultiLineString, MultiPolygon, Polygon } from "geojson";

export type OutageKind =
  | "accident"
  | "repairs"
  | "disrupted_heat_supply_zone"
  | "no_heat_supply_zone";

export type OutageState = "published" | "active" | "overdue" | "restored";

// One row of the outage_status view.
export interface OutageProperties {
  id: string;
  kind: OutageKind;
  state: OutageState;
  name: string | null;
  region: string | null;
  addresses: string | null;
  starts_at: string | null;
  expected_until: string | null;
  published_at: string | null;
  first_seen_at: string;
  last_seen_at: string;
  buildings: number;
  residents: number;
  heated_residents: number;
}

export interface DistrictProperties {
  code: string;
  name: string;
  residents: number;
  heated_residents: number;
  affected_buildings: number;
  affected_residents: number;
}

export interface NetworkProperties {
  kind: "hot_water" | "steam" | "planned";
  length_m: number;
}

export interface RiskFactor {
  feature: string;
  value: number | null;
  contribution: number;
}

export interface RiskProperties {
  id: string;
  percentile: number;
  top: boolean;
  scored_at: string;
  factors: RiskFactor[];
  features: Record<string, number | null>;
}

export interface ModelRun {
  model: string;
  trained_at: string;
  metrics: {
    k3?: Record<string, number>;
    test_accidents?: number;
    cutoff?: string;
    [key: string]: unknown;
  };
}

export type Selection = { kind: "outage" | "cell"; id: string } | null;

export type Outages = FeatureCollection<MultiPolygon, OutageProperties>;
export type Risk = FeatureCollection<Polygon, RiskProperties>;
export type Districts = FeatureCollection<MultiPolygon, DistrictProperties>;
export type Network = FeatureCollection<MultiLineString, NetworkProperties>;

export interface Summary {
  last_poll_at: string | null;
  freshness_minutes: number | null;
  outages_by_state: Partial<Record<OutageState, number>>;
  current_outages_by_kind: Partial<Record<OutageKind, number>>;
  affected_buildings: number;
  affected_residents: number;
  affected_heated_residents: number;
  temperature_now_c: number | null;
  temperature_min_24h_c: number | null;
}
