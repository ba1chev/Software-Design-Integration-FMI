import type { LngLatBoundsLike } from "maplibre-gl";
import type { Position } from "geojson";

// Bounding box of any nested coordinate array.
export function boundsOf(coordinates: unknown): LngLatBoundsLike | null {
  let minX = Infinity;
  let minY = Infinity;
  let maxX = -Infinity;
  let maxY = -Infinity;

  const visit = (value: unknown) => {
    if (!Array.isArray(value)) {
      return;
    }
    if (typeof value[0] === "number") {
      const [x, y] = value as Position;
      minX = Math.min(minX, x);
      minY = Math.min(minY, y);
      maxX = Math.max(maxX, x);
      maxY = Math.max(maxY, y);
      return;
    }
    value.forEach(visit);
  };
  visit(coordinates);

  return Number.isFinite(minX) ? [[minX, minY], [maxX, maxY]] : null;
}
