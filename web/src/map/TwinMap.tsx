import { useEffect, useRef, useState } from "react";
import {
  Map,
  Marker,
  NavigationControl,
  ScaleControl,
  type GeoJSONSource,
  type MapMouseEvent
} from "maplibre-gl";

import type { Districts, Network, Outages, PlanPieces, Risk, Selection } from "../api/types";
import { boundsOf } from "./geometry";
import {
  BASEMAP_STYLE,
  CLICKABLE_LAYERS,
  LAYER_GROUPS,
  LAYERS,
  PLAN_LAYERS,
  RISK_LAYER,
  SOFIA_CENTER,
  type LayerGroup
} from "./mapLayers";

interface TwinMapProps {
  outages: Outages | null;
  districts: Districts | null;
  network: Network | null;
  risk: Risk | null;
  plan: PlanPieces | null;
  visible: Record<LayerGroup, boolean>;
  selection: Selection;
  onSelect: (selection: Selection) => void;
  // Address picked in the address lookup.
  place: { longitude: number; latitude: number } | null;
}

const EMPTY: GeoJSON.FeatureCollection = { type: "FeatureCollection", features: [] };

// Margin around a fitted feature, on top of the
// panel padding that the map already has.
const FIT_PADDING = 80;
// The panel covers the left of the map, so the
// visual centre is moved to the free part.
const PANEL_PADDING = { top: 0, bottom: 0, left: 420, right: 0 };

export default function TwinMap(props: TwinMapProps) {
  const { outages, districts, network, risk, plan, visible, selection, onSelect, place } = props;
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
    instance.addControl(new NavigationControl({ showCompass: false }), "top-right");
    instance.addControl(new ScaleControl({ unit: "metric" }), "bottom-right");
    instance.setPadding(PANEL_PADDING);

    instance.on("load", () => {
      for (const name of ["districts", "risk", "network", "plan", "outages"]) {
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

  useSourceData(map, "outages", outages);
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

  // The picked address gets a pin and the map
  // flies to it, close enough to see the street.
  const longitude = place?.longitude;
  const latitude = place?.latitude;
  useEffect(() => {
    if (!map || longitude === undefined || latitude === undefined) {
      return;
    }
    const marker = new Marker({ color: "#b91c1c" }).setLngLat([longitude, latitude]).addTo(map);
    map.flyTo({ center: [longitude, latitude], zoom: 16 });
    return () => {
      marker.remove();
    };
  }, [map, longitude, latitude]);

  // MapLibre makes its container relative, so the
  // absolute positioning lives on a wrapper.
  return (
    <div className="absolute inset-0">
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
