import type { OutageProperties } from "../api/types";
import { formatClock, formatDate, formatDuration, formatNumber } from "../format";
import { KIND_COLORS, KIND_LABELS } from "../labels";
import CloseButton from "../ui/CloseButton";
import Eyebrow from "../ui/Eyebrow";
import StateBadge from "./StateBadge";

interface OutageDetailsProps {
  outage: OutageProperties;
  onClose: () => void;
}


export default function OutageDetails({ outage, onClose }: OutageDetailsProps) {
  const now = Date.now();
  const starts = outage.starts_at ? new Date(outage.starts_at).getTime() : null;
  const until = outage.expected_until ? new Date(outage.expected_until).getTime() : null;
  const color = KIND_COLORS[outage.kind];

  return (
    <div className="animate-rise space-y-4 p-5">
      <div className="flex items-start justify-between gap-3">
        <div>
          <div className="flex items-center gap-2 text-xs" style={{ color }}>
            <span className="glow-dot size-2.5 rounded-full" style={{ backgroundColor: color }} />
            {KIND_LABELS[outage.kind]}
          </div>
          <h2 className="mt-1.5 font-display text-lg leading-tight font-semibold">
            {outage.name ?? outage.region ?? "Без име"}
          </h2>
          <div className="mt-2 flex items-center gap-2">
            <StateBadge state={outage.state} />
            {starts !== null && starts <= now && <span className="text-xs text-dim">от {formatDuration(now - starts)}</span>}
          </div>
        </div>
        <CloseButton onClick={onClose} />
      </div>

      <div className="grid grid-cols-2 gap-2.5">
        <div className="rounded-2xl bg-neon/12 p-3.5 ring-1 ring-neon/20">
          <div className="text-xs text-pink-200/90">Без парно</div>
          <div className="mt-1 font-display text-2xl font-semibold">{formatNumber(outage.heated_residents)}</div>
          <div className="text-xs text-mist">души на ТЕЦ</div>
        </div>
        <div className="tile p-3.5">
          <div className="text-xs text-mist">{outage.predicted_until ? "Двойникът очаква" : "Обявено до"}</div>
          <div className="mt-1 font-display text-2xl font-semibold text-amber">
            {outage.predicted_until
              ? formatClock(new Date(outage.predicted_until))
              : until
                ? formatClock(new Date(until))
                : "—"}
          </div>
          <div className="text-xs text-mist">
            {outage.predicted_until
              ? `обявено ${until ? formatClock(new Date(until)) : "без срок"}`
              : until
                ? formatDate(outage.expected_until)
                : "не е обявено"}
          </div>
        </div>
      </div>

      {outage.state === "overdue" && until !== null && (
        <div className="rounded-2xl bg-violet-500/15 px-3.5 py-2.5 text-sm text-violet-200 ring-1 ring-violet-400/25">
          Просрочено с {formatDuration(now - until)} спрямо обявеното.
        </div>
      )}

      <dl className="tile grid grid-cols-2 gap-x-3 gap-y-2 p-3.5 text-sm">
        <dt className="text-dim">Всички жители</dt>
        <dd className="text-right font-mono tabular-nums">{formatNumber(outage.residents)}</dd>
        <dt className="text-dim">Сгради</dt>
        <dd className="text-right font-mono tabular-nums">{formatNumber(outage.buildings)}</dd>
        <dt className="text-dim">Начало</dt>
        <dd className="text-right font-mono">{formatDate(outage.starts_at)}</dd>
        <dt className="text-dim">Обявено до</dt>
        <dd className="text-right font-mono">{outage.expected_until ? formatDate(outage.expected_until) : "—"}</dd>
        {outage.predicted_until && (
          <>
            <dt className="text-dim">Прогноза (К2)</dt>
            <dd className="text-right font-mono text-amber">{formatDate(outage.predicted_until)}</dd>
          </>
        )}
      </dl>
      {outage.predicted_until && (
        <p className="text-[11px] leading-snug text-faint">
          Прогнозата на края коригира обявеното време с това колко са продължили досега възстановените прекъсвания от
          същия вид.
        </p>
      )}

      {outage.addresses && (
        <div>
          <Eyebrow>Адреси</Eyebrow>
          <p className="mt-1.5 text-sm leading-relaxed whitespace-pre-line text-mist">{outage.addresses.trim()}</p>
        </div>
      )}
    </div>
  );
}
