import type { Map } from "maplibre-gl";

// The dark OpenFreeMap style is neutral grey; it is
// tinted night blue, so the neon of the twin reads
// as light on a dark city.
const FILLS: Record<string, string> = {
  background: "#0a0f1e",
  water: "#0f1a33",
  landuse_residential: "#0d1428",
  landcover_wood: "#0c1625",
  landuse_park: "#0c1625",
  building: "#10182e"
};

const ROAD = "#1a2442";
const ROAD_CASING = "#111a31";
const LABEL = "#56658c";

export function tintBasemap(map: Map) {
  for (const layer of map.getStyle().layers) {
    const fill = FILLS[layer.id];
    if (fill) {
      map.setPaintProperty(layer.id, layer.type === "background" ? "background-color" : "fill-color", fill);
    } else if (layer.type === "line" && /^(highway|road|railway|aeroway)/.test(layer.id)) {
      map.setPaintProperty(layer.id, "line-color", layer.id.includes("casing") ? ROAD_CASING : ROAD);
    } else if (layer.type === "line" && layer.id === "waterway") {
      map.setPaintProperty(layer.id, "line-color", "#13213f");
    } else if (layer.type === "symbol") {
      map.setPaintProperty(layer.id, "text-color", LABEL);
      map.setPaintProperty(layer.id, "text-halo-color", "#0a0f1e");
    }
  }
}
