import { useEffect, useRef, useState } from "react";

// Rolls a number from its last value to the new
// one, so a change of the count is seen happening.
export function useCountUp(target: number, durationMs = 700): number {
  const [shown, setShown] = useState(0);
  const shownRef = useRef(0);

  useEffect(() => {
    const from = shownRef.current;
    if (from === target || window.matchMedia("(prefers-reduced-motion: reduce)").matches) {
      shownRef.current = target;
      setShown(target);
      return;
    }
    const started = performance.now();
    let frame = requestAnimationFrame(function step(now) {
      const progress = Math.min(1, (now - started) / durationMs);
      // Ease out: fast at first, settling at the end.
      const value = Math.round(from + (target - from) * (1 - (1 - progress) ** 3));
      shownRef.current = value;
      setShown(value);
      if (progress < 1) {
        frame = requestAnimationFrame(step);
      }
    });
    return () => cancelAnimationFrame(frame);
  }, [target, durationMs]);

  return shown;
}
