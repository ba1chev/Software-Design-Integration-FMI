import { useEffect, useMemo, useRef, useState } from "react";
import {
  Map,
  Marker,
  NavigationControl,
  ScaleControl,
  type GeoJSONSource,
  type MapMouseEvent
} from "maplibre-gl";
import type { FeatureCollection, MultiPolygon } from "geojson";

import type { Districts, Network, OutageProperties, PlanPieces, Risk, Selection } from "../api/types";
import { tintBasemap } from "./basemap";
import { boundsOf, centreOf } from "./geometry";
import {
  BASEMAP_STYLE,
  CLICKABLE_LAYERS,
  LAYER_GROUPS,
  LAYERS,
  PING_LAYER,
  PLAN_LAYERS,
  RISK_LAYER,
  SOFIA_CENTER,
  type LayerGroup
} from "./mapLayers";

// What the map needs of an outage; the replay of
// the timeline draws its frames with the same.
export type MapOutage = Pick<OutageProperties, "id" | "kind" | "state" | "heated_residents">;
export type MapOutages = FeatureCollection<MultiPolygon, MapOutage>;

interface TwinMapProps {
  outages: MapOutages | null;
  districts: Districts | null;
  network: Network | null;
  risk: Risk | null;
  plan: PlanPieces | null;
  visible: Record<LayerGroup, boolean>;
  selection: Selection;
  onSelect: (selection: Selection) => void;
  // Address picked in the address lookup.
  place: { longitude: number; latitude: number } | null;
  // The timeline under the map, which the controls
  // move up for.
  timeline: boolean;
  // The wider panel of the chat, which the
  // attribution moves left for.
  wide: boolean;
}

const EMPTY: GeoJSON.FeatureCollection = { type: "FeatureCollection", features: [] };

// Margin around a fitted feature, on top of the
// padding that keeps it clear of the panels.
const FIT_PADDING = 60;
// The rail, the header, the panel on the right and
// the timeline cover the map; the visual centre is
// the free part between them.
const PANEL_PADDING = { top: 96, bottom: 110, left: 90, right: 430 };

// One pulse of the rings, in milliseconds.
const PING_MS = 1800;

export default function TwinMap(props: TwinMapProps) {
  const { outages, districts, network, risk, plan, visible, selection, onSelect, place, timeline, wide } = props;
  const container = useRef<HTMLDivElement>(null);
  const [map, setMap] = useState<Map | null>(null);
  const onSelectRef = useRef(onSelect);
  onSelectRef.current = onSelect;

  // The map is created once; it is handed to the
  // effects below only after its style has loaded.
  useEffect(() => {
    const instance = new Map({
      container: container.current!,
      style: BASEMAP_STYLE,
      center: SOFIA_CENTER,
      zoom: 11.6,
      attributionControl: { compact: true }
    });
    instance.addControl(new NavigationControl({ showCompass: false }), "bottom-left");
    instance.addControl(new ScaleControl({ unit: "metric" }), "bottom-left");
    instance.setPadding(PANEL_PADDING);

    instance.on("load", () => {
      tintBasemap(instance);
      for (const name of ["districts", "risk", "network", "plan", "outages", "outage-points"]) {
        instance.addSource(name, { type: "geojson", data: EMPTY });
      }
      LAYERS.forEach((layer) => instance.addLayer(layer));
      setMap(instance);
    });

    instance.on("click", (event: MapMouseEvent) => {
      // Hidden layers return no features, so the
      // pieces are picked only while shown.
      const [piece] = instance.queryRenderedFeatures(event.point, { layers: PLAN_LAYERS });
      if (piece) {
        onSelectRef.current({ kind: "piece", id: String(piece.properties.id) });
        return;
      }
      const [outage] = instance.queryRenderedFeatures(event.point, { layers: CLICKABLE_LAYERS });
      if (outage) {
        onSelectRef.current({ kind: "outage", id: String(outage.properties.id) });
        return;
      }
      // Hidden layers return no features, so a cell
      // is picked only while the risk layer is shown.
      const [cell] = instance.queryRenderedFeatures(event.point, { layers: [RISK_LAYER] });
      onSelectRef.current(cell ? { kind: "cell", id: String(cell.properties.id) } : null);
    });
    for (const layer of [...PLAN_LAYERS, ...CLICKABLE_LAYERS, RISK_LAYER]) {
      instance.on("mouseenter", layer, () => (instance.getCanvas().style.cursor = "pointer"));
      instance.on("mouseleave", layer, () => (instance.getCanvas().style.cursor = ""));
    }

    return () => {
      setMap(null);
      instance.remove();
    };
  }, []);

  // Every outage also as a point, for its glow,
  // its pulse and a dot that is easy to click.
  const points = useMemo(() => outagePoints(outages), [outages]);

  useSourceData(map, "outages", outages);
  useSourceData(map, "outage-points", points);
  useSourceData(map, "districts", districts);
  useSourceData(map, "network", network);
  useSourceData(map, "risk", risk);
  useSourceData(map, "plan", plan);

  useEffect(() => {
    if (!map) {
      return;
    }
    for (const [group, layers] of Object.entries(LAYER_GROUPS)) {
      const visibility = visible[group as LayerGroup] ? "visible" : "none";
      layers.forEach((layer) => map.setLayoutProperty(layer, "visibility", visibility));
    }
  }, [map, visible]);

  useEffect(() => (map ? pulse(map) : undefined), [map]);

  // Only a new selection moves the map; a refresh
  // of the data just keeps the highlight.
  const dataRef = useRef({ outages, risk, plan });
  dataRef.current = { outages, risk, plan };
  const kind = selection?.kind;
  const id = selection?.id;
  useEffect(() => {
    if (!map) {
      return;
    }
    map.setFilter("outage-selected", ["==", ["get", "id"], kind === "outage" ? id! : ""]);
    map.setFilter("risk-selected", ["==", ["get", "id"], kind === "cell" ? id! : ""]);
    map.setFilter("plan-selected", ["==", ["get", "id"], kind === "piece" ? id! : ""]);
    const sources = { outage: dataRef.current.outages, cell: dataRef.current.risk, piece: dataRef.current.plan };
    const features: GeoJSON.Feature[] = kind ? (sources[kind]?.features ?? []) : [];
    const feature = features.find((item) => item.properties?.id === id);
    const bounds = feature && "coordinates" in feature.geometry && boundsOf(feature.geometry.coordinates);
    if (bounds) {
      map.fitBounds(bounds, { padding: FIT_PADDING, maxZoom: kind === "outage" ? 16 : 14.5 });
    }
  }, [map, kind, id]);

  // The picked address gets a glowing pin and the
  // map flies to it, close enough to see the street.
  const longitude = place?.longitude;
  const latitude = place?.latitude;
  useEffect(() => {
    if (!map || longitude === undefined || latitude === undefined) {
      return;
    }
    const element = document.createElement("div");
    element.className = "place-pin";
    const marker = new Marker({ element }).setLngLat([longitude, latitude]).addTo(map);
    map.flyTo({ center: [longitude, latitude], zoom: 16 });
    return () => {
      marker.remove();
    };
  }, [map, longitude, latitude]);

  // MapLibre makes its container relative, so the
  // absolute positioning lives on a wrapper.
  return (
    <div className={`twin-map absolute inset-0 ${timeline ? "with-timeline" : ""} ${wide ? "wide-panel" : ""}`}>
      <div ref={container} className="h-full w-full" />
    </div>
  );
}

function useSourceData(map: Map | null, source: string, data: GeoJSON.FeatureCollection | null) {
  useEffect(() => {
    if (map && data) {
      (map.getSource(source) as GeoJSONSource).setData(data);
    }
  }, [map, source, data]);
}

function outagePoints(outages: MapOutages | null): GeoJSON.FeatureCollection | null {
  if (!outages) {
    return null;
  }
  const features: GeoJSON.Feature[] = [];
  for (const feature of outages.features) {
    const centre = feature.geometry && centreOf(feature.geometry.coordinates);
    if (centre) {
      features.push({ type: "Feature", geometry: { type: "Point", coordinates: centre }, properties: feature.properties });
    }
  }
  return { type: "FeatureCollection", features };
}

// Grows the rings of the breakdowns and fades them,
// about 30 times a second; still for people who
// asked their system for less motion.
function pulse(map: Map): () => void {
  if (window.matchMedia("(prefers-reduced-motion: reduce)").matches) {
    map.setPaintProperty(PING_LAYER, "circle-radius", 12);
    map.setPaintProperty(PING_LAYER, "circle-stroke-opacity", 0.6);
    return () => undefined;
  }
  let frame = 0;
  let last = 0;
  const step = (now: number) => {
    frame = requestAnimationFrame(step);
    if (now - last < 33) {
      return;
    }
    last = now;
    const phase = (now % PING_MS) / PING_MS;
    map.setPaintProperty(PING_LAYER, "circle-radius", 6 + phase * 26);
    map.setPaintProperty(PING_LAYER, "circle-stroke-opacity", 0.9 * (1 - phase));
  };
  frame = requestAnimationFrame(step);
  return () => cancelAnimationFrame(frame);
}
