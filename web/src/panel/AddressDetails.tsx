import type { Address } from "../api/types";
import { formatAddress, formatDate, formatNumber } from "../format";
import { KIND_COLORS, KIND_LABELS } from "../labels";
import StateBadge from "./StateBadge";

interface AddressDetailsProps {
  address: Address;
  onOutage: (id: string) => void;
  onClose: () => void;
}

export default function AddressDetails({ address, onOutage, onClose }: AddressDetailsProps) {
  const heatless = address.outages.filter((outage) => outage.state !== "published");
  const upcoming = address.outages.filter((outage) => outage.state === "published");

  return (
    <div className="space-y-3 px-4 py-3">
      <div className="flex items-start justify-between gap-2">
        <div>
          <div className="text-xs font-medium text-slate-500">Справка по адрес</div>
          <h2 className="mt-1 text-base font-semibold leading-tight text-slate-900">{formatAddress(address)}</h2>
          {address.district && <div className="text-xs text-slate-500">район {address.district}</div>}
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

      <div
        className={`rounded-xl px-3 py-2.5 text-sm ring-1 ${
          heatless.length ? "bg-red-50 text-red-800 ring-red-200" : "bg-emerald-50 text-emerald-800 ring-emerald-200"
        }`}
      >
        {heatless.length ? "Адресът е в зона на прекъсване." : "Няма прекъсване на този адрес в момента."}
        {upcoming.length > 0 && <span className="block text-xs">Предстоят {upcoming.length} обявени прекъсвания.</span>}
      </div>

      {address.outages.map((outage) => (
        <button
          key={outage.id}
          type="button"
          onClick={() => onOutage(outage.id)}
          className="block w-full rounded-xl px-3 py-2 text-left ring-1 ring-slate-200 hover:bg-slate-50"
        >
          <div className="flex items-center justify-between gap-2">
            <span className="flex items-center gap-2 text-sm font-medium text-slate-800">
              <span className="size-2.5 rounded-full" style={{ backgroundColor: KIND_COLORS[outage.kind] }} />
              {KIND_LABELS[outage.kind]}
            </span>
            <StateBadge state={outage.state} />
          </div>
          <dl className="mt-1.5 grid grid-cols-2 gap-x-3 gap-y-1 text-xs">
            <dt className="text-slate-500">Начало</dt>
            <dd className="text-right">{formatDate(outage.starts_at)}</dd>
            <dt className="text-slate-500">Обявено до</dt>
            <dd className="text-right">{outage.expected_until ? formatDate(outage.expected_until) : "не е обявено"}</dd>
            {outage.predicted_until && (
              <>
                <dt className="text-slate-500">Прогноза (К2)</dt>
                <dd className="text-right font-medium text-slate-800">{formatDate(outage.predicted_until)}</dd>
              </>
            )}
          </dl>
        </button>
      ))}

      <dl className="grid grid-cols-2 gap-x-3 gap-y-2 text-sm">
        <dt className="text-slate-500">Жители на ТЕЦ</dt>
        <dd className="text-right tabular-nums">{formatNumber(address.heated_residents ?? 0)}</dd>
        <dt className="text-slate-500">Година на строеж</dt>
        <dd className="text-right tabular-nums">{address.built_year ?? "—"}</dd>
        <dt className="text-slate-500">Риск на района</dt>
        <dd className="text-right tabular-nums">
          {address.risk_percentile === null ? "—" : `P${Math.round(address.risk_percentile)}`}
        </dd>
      </dl>
      <p className="text-[11px] leading-snug text-slate-500">
        Рискът е перцентилът на клетката 500 × 500 м около адреса (най-рисковите 20 % са P80 и нагоре). Данни за
        сградата: преброяване 2011.
      </p>
    </div>
  );
}
