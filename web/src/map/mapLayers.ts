import type { ExpressionSpecification, LayerSpecification } from "maplibre-gl";

import { KIND_COLORS, NETWORK_COLOR, OVERDUE_COLOR, PLAN_COLORS } from "../labels";

export const BASEMAP_STYLE = "https://tiles.openfreemap.org/styles/dark";
export const SOFIA_CENTER: [number, number] = [23.3219, 42.6977];

const kindColor: ExpressionSpecification = [
  "match",
  ["get", "kind"],
  "accident", KIND_COLORS.accident,
  "no_heat_supply_zone", KIND_COLORS.no_heat_supply_zone,
  "disrupted_heat_supply_zone", KIND_COLORS.disrupted_heat_supply_zone,
  "repairs", KIND_COLORS.repairs,
  "#8b9bc7"
];

// Share of the district's residents on district
// heating that are without heating now, as a faint
// pink wash under the outages.
const affectedShare: ExpressionSpecification = [
  "/",
  ["get", "affected_residents"],
  ["max", ["get", "heated_residents"], 1]
];

// Supply zones are large and drawn under the
// accidents, so a breakdown is never hidden.
const zoneKinds = ["no_heat_supply_zone", "disrupted_heat_supply_zone"];

const heatless: ExpressionSpecification = ["in", ["get", "state"], ["literal", ["active", "overdue"]]];

// The glow of an outage grows with the people it
// leaves without heating, and with the zoom.
const glowSize: ExpressionSpecification = [
  "interpolate", ["linear"], ["sqrt", ["max", ["get", "heated_residents"], 0]],
  0, 10,
  30, 20,
  100, 36,
  250, 54
];

export const LAYER_GROUPS = {
  districts: ["districts-fill", "districts-line", "districts-label"],
  risk: ["risk-fill", "risk-top"],
  network: ["network-glow", "network-line", "network-planned"],
  plan: ["plan-casing", "plan-glow", "plan-age", "plan-recommended"],
  outages: [
    "zones-fill",
    "zones-line",
    "outages-fill",
    "outages-line",
    "outages-overdue",
    "outages-glow",
    "outages-ping",
    "outages-core"
  ]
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
        0, "rgba(255, 77, 141, 0)",
        0.05, "rgba(255, 77, 141, 0.06)",
        0.25, "rgba(255, 77, 141, 0.16)"
      ]
    }
  },
  {
    id: "districts-line",
    type: "line",
    source: "districts",
    paint: { "line-color": "#2a3a63", "line-width": 1, "line-dasharray": [3, 2] }
  },
  {
    id: "risk-fill",
    type: "fill",
    source: "risk",
    paint: {
      "fill-color": [
        "interpolate", ["linear"], ["get", "percentile"],
        50, "#ffb547",
        80, "#ff7a45",
        95, "#ff4d8d",
        100, "#ff2e63"
      ],
      "fill-opacity": ["interpolate", ["linear"], ["get", "percentile"], 0, 0, 50, 0.04, 80, 0.22, 100, 0.5]
    }
  },
  {
    id: "risk-top",
    type: "line",
    source: "risk",
    filter: ["==", ["get", "top"], true],
    paint: { "line-color": "#ff4d8d", "line-width": 0.6, "line-opacity": 0.45 }
  },
  {
    id: "risk-selected",
    type: "line",
    source: "risk",
    filter: ["==", ["get", "id"], ""],
    paint: { "line-color": "#ffffff", "line-width": 2.5 }
  },
  {
    id: "network-glow",
    type: "line",
    source: "network",
    filter: ["!=", ["get", "kind"], "planned"],
    layout: { "line-cap": "round", "line-join": "round" },
    paint: {
      "line-color": NETWORK_COLOR,
      "line-width": ["interpolate", ["linear"], ["zoom"], 11, 5, 15, 12],
      "line-blur": ["interpolate", ["linear"], ["zoom"], 11, 4, 15, 8],
      "line-opacity": 0.14
    }
  },
  {
    id: "network-line",
    type: "line",
    source: "network",
    filter: ["!=", ["get", "kind"], "planned"],
    layout: { "line-cap": "round", "line-join": "round" },
    paint: {
      "line-color": ["match", ["get", "kind"], "steam", "#9af1ff", NETWORK_COLOR],
      "line-width": ["interpolate", ["linear"], ["zoom"], 11, 1.1, 15, 2.6],
      "line-opacity": 0.6
    }
  },
  {
    id: "network-planned",
    type: "line",
    source: "network",
    filter: ["==", ["get", "kind"], "planned"],
    paint: {
      "line-color": "#4a5a85",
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
      "line-color": "#0a0f1e",
      "line-width": ["interpolate", ["linear"], ["zoom"], 11, 5, 15, 10]
    }
  },
  {
    id: "plan-glow",
    type: "line",
    source: "plan",
    filter: ["==", ["get", "plan"], "recommended"],
    layout: { "line-cap": "round", "line-join": "round" },
    paint: {
      "line-color": PLAN_COLORS.recommended,
      "line-width": ["interpolate", ["linear"], ["zoom"], 11, 10, 15, 20],
      "line-blur": 8,
      "line-opacity": 0.35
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
      "line-color": "#ffffff",
      "line-width": ["interpolate", ["linear"], ["zoom"], 11, 5, 15, 10],
      "line-opacity": 0.7
    }
  },
  {
    id: "zones-fill",
    type: "fill",
    source: "outages",
    filter: ["in", ["get", "kind"], ["literal", zoneKinds]],
    paint: {
      "fill-color": kindColor,
      "fill-opacity": ["case", ["==", ["get", "state"], "published"], 0.06, 0.14]
    }
  },
  {
    id: "zones-line",
    type: "line",
    source: "outages",
    filter: ["in", ["get", "kind"], ["literal", zoneKinds]],
    paint: { "line-color": kindColor, "line-width": 1.4, "line-opacity": 0.8 }
  },
  {
    id: "outages-fill",
    type: "fill",
    source: "outages",
    filter: ["!", ["in", ["get", "kind"], ["literal", zoneKinds]]],
    paint: {
      "fill-color": kindColor,
      "fill-opacity": ["case", ["==", ["get", "state"], "published"], 0.18, 0.42]
    }
  },
  {
    id: "outages-line",
    type: "line",
    source: "outages",
    filter: ["!", ["in", ["get", "kind"], ["literal", zoneKinds]]],
    paint: { "line-color": kindColor, "line-width": 1.6 }
  },
  {
    id: "outages-overdue",
    type: "line",
    source: "outages",
    filter: ["==", ["get", "state"], "overdue"],
    paint: { "line-color": OVERDUE_COLOR, "line-width": 2.5, "line-dasharray": [2, 1] }
  },
  {
    id: "outage-selected",
    type: "line",
    source: "outages",
    filter: ["==", ["get", "id"], ""],
    paint: { "line-color": "#ffffff", "line-width": 3 }
  },
  {
    id: "outages-glow",
    type: "circle",
    source: "outage-points",
    paint: {
      "circle-color": kindColor,
      "circle-radius": ["interpolate", ["linear"], ["zoom"], 10, ["*", 0.6, glowSize], 13, ["*", 1.3, glowSize], 16, ["*", 2.6, glowSize]],
      "circle-blur": 1,
      "circle-opacity": ["case", heatless, 0.5, 0.18]
    }
  },
  {
    // Rings that pulse out of the breakdowns; the
    // radius and opacity are animated by the map.
    id: "outages-ping",
    type: "circle",
    source: "outage-points",
    filter: ["all", heatless, ["in", ["get", "kind"], ["literal", ["accident", "no_heat_supply_zone"]]]],
    paint: {
      "circle-radius": 6,
      "circle-color": "rgba(0, 0, 0, 0)",
      "circle-stroke-color": kindColor,
      "circle-stroke-width": 2,
      "circle-stroke-opacity": 0
    }
  },
  {
    id: "outages-core",
    type: "circle",
    source: "outage-points",
    paint: {
      "circle-color": kindColor,
      "circle-radius": ["interpolate", ["linear"], ["zoom"], 10, 2.5, 15, 5],
      "circle-stroke-color": "#0a0f1e",
      "circle-stroke-width": 1,
      "circle-opacity": ["case", heatless, 1, 0.5]
    }
  },
  {
    id: "districts-label",
    type: "symbol",
    source: "districts",
    maxzoom: 13,
    layout: {
      "text-field": ["get", "name"],
      "text-font": ["Noto Sans Bold"],
      "text-size": 11,
      "text-transform": "uppercase",
      "text-letter-spacing": 0.2
    },
    paint: {
      "text-color": "#8b9bc7",
      "text-halo-color": "rgba(10, 15, 30, 0.9)",
      "text-halo-width": 1.5
    }
  }
];

export const PING_LAYER = "outages-ping";

// Layers that react to a click on an outage,
// the small accidents before the large zones.
export const CLICKABLE_LAYERS = ["outages-core", "outages-fill", "zones-fill"];

// A click that hits no outage selects a cell.
export const RISK_LAYER = "risk-fill";

// Plan pieces are picked before everything else,
// because they are thin lines on top of the zones.
export const PLAN_LAYERS = ["plan-recommended", "plan-age"];
