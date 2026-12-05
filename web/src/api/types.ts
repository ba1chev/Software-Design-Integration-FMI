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
  district: string | null;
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

export type Selection = { kind: "outage" | "cell" | "piece"; id: string } | null;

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

// What a typical accident costs and how often
// accidents happen, as measured by the twin.
export interface PlanImpact {
  residents_per_accident: number;
  hours_per_accident: number;
  trunk_share: number;
  accidents_per_day: number;
}

export interface PlanPiece {
  id: string;
  segment_id: string;
  cell_id: string;
  district: string | null;
  kind: "hot_water" | "steam";
  length_m: number;
  // Resident-hours avoided per year (K1).
  value: number;
  percentile: number;
  built_year: number | null;
  factors: RiskFactor[];
  geometry: MultiLineString;
}

export interface PlanRecommendation {
  budget_km: number;
  base_k1: number;
  recommended: PlanPiece[];
  recommended_km: number;
  avoided_recommended: number;
  age: PlanPiece[];
  age_km: number;
  avoided_age: number;
  impact: PlanImpact;
}

export interface PlanScenario {
  replaced: string[];
  temperature: number | null;
  horizon_days: number;
}

export interface PlanEstimate {
  mean: number;
  low: number;
  high: number;
}

export interface PlanOutcome {
  accidents: PlanEstimate;
  k1: PlanEstimate;
}

export interface PlanSimulation {
  scenario: PlanScenario;
  base: PlanOutcome;
  result: PlanOutcome;
  replaced_km: number;
  cold_multiplier: number;
  impact: PlanImpact;
}

// K1 backtest per budget in km: shares of the
// real resident-hours each plan would avoid.
export interface PlanBacktest {
  recommended: number;
  age: number;
  history: number;
  gain: number | null;
  gain_history: number | null;
}

export interface PlanPieceProperties {
  id: string;
  plan: "recommended" | "age";
}

export type PlanPieces = FeatureCollection<MultiLineString, PlanPieceProperties>;

export interface AssistantMessage {
  role: "user" | "assistant";
  content: string;
}

export interface AssistantCall {
  tool: string;
  arguments: Record<string, unknown>;
  error: string | null;
}

export interface AssistantInfo {
  provider: "ollama" | "bedrock";
  model: string;
  // Why the assistant cannot answer, e.g. no AWS credentials.
  problem?: string | null;
}

export interface AssistantAnswer extends AssistantInfo {
  answer: string;
  calls: AssistantCall[];
  seconds: number;
}

// One turn on the screen: the text plus, for the
// assistant, the calls behind it or the error.
export interface ChatTurn extends AssistantMessage {
  calls?: AssistantCall[];
  seconds?: number;
  error?: boolean;
}
