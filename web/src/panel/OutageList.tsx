import type { Outages } from "../api/types";
import { formatDate, formatNumber } from "../format";
import { KIND_COLORS, KIND_LABELS } from "../labels";
import StateBadge from "./StateBadge";

interface OutageListProps {
  outages: Outages;
  selectedId: string | null;
  onSelect: (id: string) => void;
}

export default function OutageList({ outages, selectedId, onSelect }: OutageListProps) {
  // The outages that leave the most people
  // without heating come first.
  const items = [...outages.features].sort(
    (a, b) => b.properties.heated_residents - a.properties.heated_residents
  );

  return (
    <ul className="divide-y divide-slate-100">
      {items.map(({ properties: outage }) => (
        <li key={outage.id}>
          <button
            type="button"
            onClick={() => onSelect(outage.id)}
            className={`flex w-full items-start gap-3 px-4 py-2.5 text-left transition hover:bg-slate-50 ${
              outage.id === selectedId ? "bg-slate-100" : ""
            }`}
          >
            <span
              className="mt-1.5 size-2.5 shrink-0 rounded-full"
              style={{ backgroundColor: KIND_COLORS[outage.kind] }}
            />
            <span className="min-w-0 flex-1">
              <span className="block truncate text-sm font-medium text-slate-800">
                {outage.name ?? outage.region ?? "Без име"}
              </span>
              <span className="block text-xs text-slate-500">
                {KIND_LABELS[outage.kind]} ·{" "}
                {outage.expected_until ? `до ${formatDate(outage.expected_until)}` : "без обявен срок"}
              </span>
            </span>
            <span className="flex flex-col items-end gap-1">
              <span className="text-sm font-semibold tabular-nums text-slate-700">
                {formatNumber(outage.heated_residents)}
              </span>
              <StateBadge state={outage.state} />
            </span>
          </button>
        </li>
      ))}
    </ul>
  );
}
