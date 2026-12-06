import type { OutageProperties } from "../api/types";
import { formatDate, formatDuration, formatNumber } from "../format";
import { KIND_COLORS, KIND_LABELS } from "../labels";
import StateBadge from "./StateBadge";

interface OutageDetailsProps {
  outage: OutageProperties;
  onClose: () => void;
}

export default function OutageDetails({ outage, onClose }: OutageDetailsProps) {
  const now = Date.now();
  const starts = outage.starts_at ? new Date(outage.starts_at).getTime() : null;
  const until = outage.expected_until ? new Date(outage.expected_until).getTime() : null;

  return (
    <div className="space-y-3 px-4 py-3">
      <div className="flex items-start justify-between gap-2">
        <div>
          <div className="flex items-center gap-2 text-xs font-medium text-slate-500">
            <span className="size-2.5 rounded-full" style={{ backgroundColor: KIND_COLORS[outage.kind] }} />
            {KIND_LABELS[outage.kind]}
          </div>
          <h2 className="mt-1 text-base font-semibold leading-tight text-slate-900">
            {outage.name ?? outage.region ?? "Без име"}
          </h2>
        </div>
        <button
          type="button"
          onClick={onClose}
          className="rounded-lg px-2 py-1 text-sm text-slate-500 hover:bg-slate-100"
          aria-label="Затвори"
        >
          ✕
        </button>
      </div>

      <div className="flex items-center gap-2">
        <StateBadge state={outage.state} />
        {starts !== null && starts <= now && (
          <span className="text-xs text-slate-500">от {formatDuration(now - starts)}</span>
        )}
      </div>

      <dl className="grid grid-cols-2 gap-x-3 gap-y-2 text-sm">
        <dt className="text-slate-500">Жители на ТЕЦ</dt>
        <dd className="text-right font-semibold tabular-nums">{formatNumber(outage.heated_residents)}</dd>
        <dt className="text-slate-500">Всички жители</dt>
        <dd className="text-right tabular-nums">{formatNumber(outage.residents)}</dd>
        <dt className="text-slate-500">Сгради</dt>
        <dd className="text-right tabular-nums">{formatNumber(outage.buildings)}</dd>
        <dt className="text-slate-500">Начало</dt>
        <dd className="text-right">{formatDate(outage.starts_at)}</dd>
        <dt className="text-slate-500">Очаквано до</dt>
        <dd className={`text-right ${outage.state === "overdue" ? "font-medium text-violet-700" : ""}`}>
          {outage.expected_until ? formatDate(outage.expected_until) : "не е обявено"}
          {until !== null && outage.state === "overdue" && (
            <span className="block text-xs">просрочено с {formatDuration(now - until)}</span>
          )}
        </dd>
        {outage.predicted_until && (
          <>
            <dt className="text-slate-500">Прогноза на двойника</dt>
            <dd className="text-right font-medium text-slate-800">
              {formatDate(outage.predicted_until)}
              <span className="block text-xs font-normal text-slate-500">К2 · по възстановените досега</span>
            </dd>
          </>
        )}
      </dl>

      {outage.addresses && (
        <div>
          <div className="text-xs font-medium uppercase tracking-wide text-slate-500">Адреси</div>
          <p className="mt-1 whitespace-pre-line text-sm text-slate-700">
            {outage.addresses.trim()}
          </p>
        </div>
      )}
    </div>
  );
}
