import type { Outages } from "../api/types";
import { formatClock, formatDate, formatDuration, formatNumber } from "../format";
import { KIND_COLORS, KIND_LABELS, OVERDUE_COLOR } from "../labels";

interface OutageListProps {
  outages: Outages;
  selectedId: string | null;
  onSelect: (id: string) => void;
}


export default function OutageList({ outages, selectedId, onSelect }: OutageListProps) {
  // The outages that leave the most people
  // without heating come first.
  const items = [...outages.features].sort((a, b) => b.properties.heated_residents - a.properties.heated_residents);
  const now = Date.now();

  if (items.length === 0) {
    return <p className="tile px-3 py-3 text-sm text-mist">Няма прекъсвания на картата в момента.</p>;
  }

  return (
    <ul className="space-y-1.5">
      {items.map(({ properties: outage }) => {
        const color = outage.state === "overdue" ? OVERDUE_COLOR : KIND_COLORS[outage.kind];
        const heatless = outage.state === "active" || outage.state === "overdue";
        const until = outage.expected_until ? new Date(outage.expected_until).getTime() : null;
        return (
          <li key={outage.id}>
            <button
              type="button"
              onClick={() => onSelect(outage.id)}
              className={`flex w-full items-center gap-3 rounded-2xl px-3 py-2.5 text-left transition ${
                outage.id === selectedId
                  ? "bg-white/10 ring-1 ring-white/15"
                  : "bg-white/[0.035] hover:bg-white/[0.07]"
              }`}
            >
              <span
                className={`size-2.5 shrink-0 rounded-full ${heatless ? "glow-dot" : "opacity-60"}`}
                style={{ backgroundColor: color, color }}
              />
              <span className="min-w-0 flex-1">
                <span className="block truncate text-sm">{outage.name ?? outage.region ?? "Без име"}</span>
                <span className="block truncate text-xs text-dim">
                  {outage.state === "overdue" && until !== null ? (
                    <span className="text-violet-300">просрочено с {formatDuration(now - until)}</span>
                  ) : outage.state === "published" ? (
                    <span className="text-cyan-200">от {formatDate(outage.starts_at)}</span>
                  ) : (
                    <>
                      {KIND_LABELS[outage.kind]} · {until ? `до ${formatDate(outage.expected_until)}` : "без обявен срок"}
                    </>
                  )}
                  {outage.predicted_until && outage.state !== "overdue" && (
                    <span className="text-amber"> · прогноза {formatClock(new Date(outage.predicted_until))}</span>
                  )}
                </span>
              </span>
              <span className="font-mono text-sm tabular-nums">{formatNumber(outage.heated_residents)}</span>
            </button>
          </li>
        );
      })}
    </ul>
  );
}
