import { useEffect, useRef, useState } from "react";
import {
  Map,
  NavigationControl,
  ScaleControl,
  type GeoJSONSource,
  type MapMouseEvent
} from "maplibre-gl";

import type { Districts, Network, Outages, Risk, Selection } from "../api/types";
import { boundsOf } from "./geometry";
import {
  BASEMAP_STYLE,
  CLICKABLE_LAYERS,
  LAYER_GROUPS,
  LAYERS,
  RISK_LAYER,
  SOFIA_CENTER,
  type LayerGroup
} from "./mapLayers";

interface TwinMapProps {
  outages: Outages | null;
  districts: Districts | null;
  network: Network | null;
  risk: Risk | null;
  visible: Record<LayerGroup, boolean>;
  selection: Selection;
  onSelect: (selection: Selection) => void;
}

const EMPTY: GeoJSON.FeatureCollection = { type: "FeatureCollection", features: [] };

// Margin around a fitted feature, on top of the
// panel padding that the map already has.
const FIT_PADDING = 80;
// The panel covers the left of the map, so the
// visual centre is moved to the free part.
const PANEL_PADDING = { top: 0, bottom: 0, left: 420, right: 0 };

export default function TwinMap(props: TwinMapProps) {
  const { outages, districts, network, risk, visible, selection, onSelect } = props;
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
      for (const name of ["districts", "risk", "network", "outages"]) {
        instance.addSource(name, { type: "geojson", data: EMPTY });
      }
      LAYERS.forEach((layer) => instance.addLayer(layer));
      setMap(instance);
    });

    instance.on("click", (event: MapMouseEvent) => {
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
    for (const layer of [...CLICKABLE_LAYERS, RISK_LAYER]) {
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
  const dataRef = useRef({ outages, risk });
  dataRef.current = { outages, risk };
  const kind = selection?.kind;
  const id = selection?.id;
  useEffect(() => {
    if (!map) {
      return;
    }
    map.setFilter("outage-selected", ["==", ["get", "id"], kind === "outage" ? id! : ""]);
    map.setFilter("risk-selected", ["==", ["get", "id"], kind === "cell" ? id! : ""]);
    const source = kind === "outage" ? dataRef.current.outages : dataRef.current.risk;
    const feature = source?.features.find((item) => item.properties.id === id);
    const bounds = feature && boundsOf(feature.geometry.coordinates);
    if (bounds) {
      map.fitBounds(bounds, { padding: FIT_PADDING, maxZoom: kind === "cell" ? 14.5 : 16 });
    }
  }, [map, kind, id]);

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
