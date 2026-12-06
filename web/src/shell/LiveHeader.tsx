import type { ReactNode } from "react";

import { formatMoment, formatNumber } from "../format";
import { useCountUp } from "../hooks/useCountUp";


interface LiveHeaderProps {
  residents: number | null;
  // Moment of the replay, or null while live.
  replayAt: number | null;
  offline: boolean;
  // Room for the wider panel of the chat.
  wide: boolean;
  children: ReactNode;
}

// The one number that matters, large, rolling to
// every new value: people without heating now, or
// at the moment the timeline is showing.
export default function LiveHeader({ residents, replayAt, offline, wide, children }: LiveHeaderProps) {
  const shown = useCountUp(residents ?? 0, replayAt === null ? 900 : 240);
  const live = replayAt === null;

  return (
    <header
      className={`pointer-events-none absolute top-5 left-[104px] z-10 flex items-center gap-5 transition-[right] duration-300 ${
        wide ? "right-[600px]" : "right-[440px]"
      }`}
    >
      <div className="flex min-w-0 flex-1 items-center gap-4">
        <span
          className={`inline-flex shrink-0 items-center gap-2 text-[11px] font-medium tracking-[0.25em] ${
            live ? "text-pink-300" : "text-amber"
          }`}
        >
          <span className={`size-2 rounded-full ${live ? "animate-live bg-neon" : "bg-amber"}`} />
          {live ? "НА ЖИВО" : `ПОВТОРЕНИЕ · ${formatMoment(replayAt)}`}
        </span>
        <span
          className="glow-amber font-display text-[44px] leading-none font-bold text-amber tabular-nums"
          aria-live="polite"
        >
          {residents === null ? "—" : formatNumber(shown)}
        </span>
        <span className="hidden text-[15px] leading-snug text-mist xl:block">
          души в София {live ? "са" : "бяха"} без парно
          <br />
          {live ? "в момента" : "в този момент"}
        </span>
        {offline && (
          <span className="rounded-full bg-neon/15 px-3 py-1 text-xs text-pink-200 ring-1 ring-neon/30">
            Няма връзка с Twin API, данните са от последното зареждане
          </span>
        )}
      </div>
      <div className="pointer-events-auto w-80 shrink-0">{children}</div>
    </header>
  );
}
