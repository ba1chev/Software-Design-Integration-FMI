import { useEffect, useMemo, useState } from "react";

import type { Timeline } from "../api/types";
import type { MapOutages } from "../map/TwinMap";

// The week in 4-hour steps; the last frame is the
// last poll, the state on the map now.
export const FRAMES = 42;
const STEP_MS = 260;

export interface Frame {
  at: number;
  residents: number;
  accidents: number;
  outages: number;
}

export interface Replay {
  frames: Frame[];
  // Shown frame, or null for the live map.
  index: number | null;
  playing: boolean;
  outages: MapOutages | null;
  seek: (index: number) => void;
  toggle: () => void;
  live: () => void;
}

// Plays the outages of the last days on the map,
// frame by frame, and back to live at the end.
export function useReplay(timeline: Timeline | null): Replay {
  const [index, setIndex] = useState<number | null>(null);
  const [playing, setPlaying] = useState(false);

  const spans = useMemo(
    () =>
      (timeline?.features ?? []).map((feature) => ({
        feature,
        start: Date.parse(feature.properties.starts_at),
        end: feature.properties.ends_at ? Date.parse(feature.properties.ends_at) : Infinity
      })),
    [timeline]
  );

  const frames = useMemo(() => {
    if (!timeline?.from || !timeline.to) {
      return [];
    }
    const from = Date.parse(timeline.from);
    const step = (Date.parse(timeline.to) - from) / FRAMES;
    return Array.from({ length: FRAMES }, (_, frame): Frame => {
      const at = from + (frame + 1) * step;
      const open = spans.filter((span) => span.start <= at && span.end > at);
      return {
        at,
        residents: open.reduce((sum, span) => sum + span.feature.properties.heated_residents, 0),
        accidents: open.filter((span) => span.feature.properties.kind === "accident").length,
        outages: open.length
      };
    });
  }, [timeline, spans]);

  const outages = useMemo((): MapOutages | null => {
    if (index === null || !frames[index]) {
      return null;
    }
    const at = frames[index].at;
    return {
      type: "FeatureCollection",
      features: spans
        .filter((span) => span.start <= at && span.end > at)
        .map(({ feature }) => ({
          type: "Feature",
          geometry: feature.geometry,
          properties: {
            id: feature.properties.id,
            kind: feature.properties.kind,
            state: "active",
            heated_residents: feature.properties.heated_residents
          }
        }))
    };
  }, [index, frames, spans]);

  useEffect(() => {
    if (!playing) {
      return;
    }
    const timer = window.setInterval(() => {
      setIndex((current) => {
        const next = current === null ? 0 : current + 1;
        if (next >= frames.length) {
          setPlaying(false);
          return null;
        }
        return next;
      });
    }, STEP_MS);
    return () => window.clearInterval(timer);
  }, [playing, frames.length]);

  return {
    frames,
    index,
    playing,
    outages,
    seek: (next) => {
      setPlaying(false);
      setIndex(next >= frames.length - 1 ? null : next);
    },
    toggle: () => {
      if (playing) {
        setPlaying(false);
        return;
      }
      // From the start, unless paused half-way.
      setIndex((current) => (current === null ? 0 : current));
      setPlaying(true);
    },
    live: () => {
      setPlaying(false);
      setIndex(null);
    }
  };
}
