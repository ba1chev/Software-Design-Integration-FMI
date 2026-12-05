import type { ExpressionSpecification, LayerSpecification } from "maplibre-gl";

import { KIND_COLORS, PLAN_COLORS } from "../labels";

export const BASEMAP_STYLE = "https://tiles.openfreemap.org/styles/positron";
export const SOFIA_CENTER: [number, number] = [23.3219, 42.6977];

const kindColor: ExpressionSpecification = [
  "match",
  ["get", "kind"],
  "accident", KIND_COLORS.accident,
  "no_heat_supply_zone", KIND_COLORS.no_heat_supply_zone,
  "disrupted_heat_supply_zone", KIND_COLORS.disrupted_heat_supply_zone,
  "repairs", KIND_COLORS.repairs,
  "#64748b"
];

// Share of the district's residents on district
// heating that are without heating now, in grey,
// so the outage colours stay the loudest.
const affectedShare: ExpressionSpecification = [
  "/",
  ["get", "affected_residents"],
  ["max", ["get", "heated_residents"], 1]
];

// Supply zones are large and drawn under the
// accidents, so a breakdown is never hidden.
const zoneKinds = ["no_heat_supply_zone", "disrupted_heat_supply_zone"];

export const LAYER_GROUPS = {
  districts: ["districts-fill", "districts-line", "districts-label"],
  risk: ["risk-fill", "risk-top"],
  network: ["network-line", "network-planned"],
  plan: ["plan-casing", "plan-age", "plan-recommended"],
  outages: ["zones-fill", "zones-line", "outages-fill", "outages-line", "outages-overdue"]
} as const;

export type LayerGroup = keyof typeof LAYER_GROUPS;

export const LAYERS: LayerSpecification[] = [
  {
    id: "districts-fill",
    type: "fill",
    source: "districts",
    paint: {
      "fill-color": [
        "interpolate", ["linear"], affectedShare,
        0, "rgba(71, 85, 105, 0)",
        0.05, "rgba(71, 85, 105, 0.1)",
        0.25, "rgba(71, 85, 105, 0.22)"
      ]
    }
  },
  {
    id: "districts-line",
    type: "line",
    source: "districts",
    paint: { "line-color": "#94a3b8", "line-width": 1, "line-dasharray": [3, 2] }
  },
  {
    id: "risk-fill",
    type: "fill",
    source: "risk",
    paint: {
      "fill-color": [
        "interpolate", ["linear"], ["get", "percentile"],
        50, "#fef9c3",
        80, "#fb923c",
        95, "#dc2626",
        100, "#7f1d1d"
      ],
      "fill-opacity": ["interpolate", ["linear"], ["get", "percentile"], 0, 0, 50, 0.08, 80, 0.4, 100, 0.6]
    }
  },
  {
    id: "risk-top",
    type: "line",
    source: "risk",
    filter: ["==", ["get", "top"], true],
    paint: { "line-color": "#b91c1c", "line-width": 0.6, "line-opacity": 0.5 }
  },
  {
    id: "risk-selected",
    type: "line",
    source: "risk",
    filter: ["==", ["get", "id"], ""],
    paint: { "line-color": "#0f172a", "line-width": 3 }
  },
  {
    id: "network-line",
    type: "line",
    source: "network",
    filter: ["!=", ["get", "kind"], "planned"],
    layout: { "line-cap": "round", "line-join": "round" },
    paint: {
      "line-color": ["match", ["get", "kind"], "steam", "#0891b2", "#0e7490"],
      "line-width": ["interpolate", ["linear"], ["zoom"], 11, 1.2, 15, 3],
      "line-opacity": 0.75
    }
  },
  {
    id: "network-planned",
    type: "line",
    source: "network",
    filter: ["==", ["get", "kind"], "planned"],
    paint: {
      "line-color": "#a3a3a3",
      "line-width": ["interpolate", ["linear"], ["zoom"], 11, 1, 15, 2.5],
      "line-dasharray": [2, 2]
    }
  },
  {
    id: "plan-casing",
    type: "line",
    source: "plan",
    layout: { "line-cap": "round", "line-join": "round" },
    paint: {
      "line-color": "#ffffff",
      "line-width": ["interpolate", ["linear"], ["zoom"], 11, 5, 15, 10]
    }
  },
  {
    id: "plan-age",
    type: "line",
    source: "plan",
    filter: ["==", ["get", "plan"], "age"],
    paint: {
      "line-color": PLAN_COLORS.age,
      "line-width": ["interpolate", ["linear"], ["zoom"], 11, 2.5, 15, 5],
      "line-dasharray": [1.2, 1]
    }
  },
  {
    id: "plan-recommended",
    type: "line",
    source: "plan",
    filter: ["==", ["get", "plan"], "recommended"],
    layout: { "line-cap": "round", "line-join": "round" },
    paint: {
      "line-color": PLAN_COLORS.recommended,
      "line-width": ["interpolate", ["linear"], ["zoom"], 11, 3, 15, 7]
    }
  },
  {
    id: "plan-selected",
    type: "line",
    source: "plan",
    filter: ["==", ["get", "id"], ""],
    layout: { "line-cap": "round" },
    paint: {
      "line-color": "#0f172a",
      "line-width": ["interpolate", ["linear"], ["zoom"], 11, 5, 15, 10],
      "line-opacity": 0.6
    }
  },
  {
    id: "zones-fill",
    type: "fill",
    source: "outages",
    filter: ["in", ["get", "kind"], ["literal", zoneKinds]],
    paint: {
      "fill-color": kindColor,
      "fill-opacity": ["case", ["==", ["get", "state"], "published"], 0.1, 0.2]
    }
  },
  {
    id: "zones-line",
    type: "line",
    source: "outages",
    filter: ["in", ["get", "kind"], ["literal", zoneKinds]],
    paint: { "line-color": kindColor, "line-width": 1.5 }
  },
  {
    id: "outages-fill",
    type: "fill",
    source: "outages",
    filter: ["!", ["in", ["get", "kind"], ["literal", zoneKinds]]],
    paint: {
      "fill-color": kindColor,
      "fill-opacity": ["case", ["==", ["get", "state"], "published"], 0.25, 0.5]
    }
  },
  {
    id: "outages-line",
    type: "line",
    source: "outages",
    filter: ["!", ["in", ["get", "kind"], ["literal", zoneKinds]]],
    paint: { "line-color": kindColor, "line-width": 1.5 }
  },
  {
    id: "outages-overdue",
    type: "line",
    source: "outages",
    filter: ["==", ["get", "state"], "overdue"],
    paint: { "line-color": "#7c3aed", "line-width": 3, "line-dasharray": [2, 1] }
  },
  {
    id: "outage-selected",
    type: "line",
    source: "outages",
    filter: ["==", ["get", "id"], ""],
    paint: { "line-color": "#0f172a", "line-width": 3.5 }
  },
  {
    id: "districts-label",
    type: "symbol",
    source: "districts",
    maxzoom: 13,
    layout: {
      "text-field": ["get", "name"],
      "text-font": ["Noto Sans Bold"],
      "text-size": 12,
      "text-transform": "uppercase",
      "text-letter-spacing": 0.08
    },
    paint: {
      "text-color": "#475569",
      "text-halo-color": "rgba(255, 255, 255, 0.9)",
      "text-halo-width": 1.5
    }
  }
];

// Layers that react to a click on an outage,
// the small accidents before the large zones.
export const CLICKABLE_LAYERS = ["outages-fill", "zones-fill"];

// A click that hits no outage selects a cell.
export const RISK_LAYER = "risk-fill";

// Plan pieces are picked before everything else,
// because they are thin lines on top of the zones.
export const PLAN_LAYERS = ["plan-recommended", "plan-age"];
