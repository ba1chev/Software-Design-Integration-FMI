import type { Address } from "../api/types";
import { formatAddress, formatClock, formatDate, formatNumber } from "../format";
import { KIND_COLORS, KIND_LABELS } from "../labels";
import CloseButton from "../ui/CloseButton";
import StateBadge from "./StateBadge";

interface AddressDetailsProps {
  address: Address;
  onOutage: (id: string) => void;
  onClose: () => void;
}


export default function AddressDetails({ address, onOutage, onClose }: AddressDetailsProps) {
  const heatless = address.outages.filter((outage) => outage.state !== "published");
  const upcoming = address.outages.filter((outage) => outage.state === "published");
  const back = heatless.find((outage) => outage.predicted_until)?.predicted_until ?? heatless[0]?.expected_until;

  return (
    <div className="animate-rise space-y-4 p-5">
      <div className="flex items-start justify-between gap-3">
        <div>
          <div className="text-xs text-cyan">Справка по адрес</div>
          <h2 className="mt-1.5 font-display text-lg leading-tight font-semibold">{formatAddress(address)}</h2>
          {address.district && <div className="text-xs text-dim">район {address.district}</div>}
        </div>
        <CloseButton onClick={onClose} />
      </div>

      {heatless.length ? (
        <div className="rounded-2xl bg-linear-to-br from-neon/25 to-amber/10 p-4 ring-1 ring-neon/30">
          <div className="font-display text-base font-semibold text-pink-100">Няма парно на този адрес</div>
          <div className="mt-1 text-sm text-mist">
            {back ? (
              <>
                Очаква се да се върне около{" "}
                <span className="font-mono text-amber">{formatWhen(back)}</span>
              </>
            ) : (
              "Без обявен срок за възстановяване."
            )}
          </div>
        </div>
      ) : (
        <div className="rounded-2xl bg-mint/10 p-4 ring-1 ring-mint/25">
          <div className="font-display text-base font-semibold text-mint">Има парно</div>
          <div className="mt-1 text-sm text-mist">Няма прекъсване на този адрес в момента.</div>
        </div>
      )}
      {upcoming.length > 0 && (
        <p className="text-xs text-cyan-200">
          Предстоят {upcoming.length} обявени {upcoming.length === 1 ? "прекъсване" : "прекъсвания"}.
        </p>
      )}

      {address.outages.map((outage) => (
        <button
          key={outage.id}
          type="button"
          onClick={() => onOutage(outage.id)}
          className="tile block w-full p-3 text-left transition hover:bg-white/[0.07]"
        >
          <div className="flex items-center justify-between gap-2">
            <span className="flex items-center gap-2 text-sm">
              <span
                className="glow-dot size-2.5 rounded-full"
                style={{ backgroundColor: KIND_COLORS[outage.kind], color: KIND_COLORS[outage.kind] }}
              />
              {KIND_LABELS[outage.kind]}
            </span>
            <StateBadge state={outage.state} />
          </div>
          <dl className="mt-2 grid grid-cols-2 gap-x-3 gap-y-1 text-xs">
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
        </button>
      ))}

      <div className="grid grid-cols-3 gap-2">
        <Fact label="Жители на ТЕЦ" value={formatNumber(address.heated_residents ?? 0)} />
        <Fact label="Построена" value={address.built_year ? String(address.built_year) : "—"} />
        <Fact
          label="Риск"
          value={address.risk_percentile === null ? "—" : `P${Math.round(address.risk_percentile)}`}
          hot={(address.risk_percentile ?? 0) >= 80}
        />
      </div>
      <p className="text-[11px] leading-snug text-faint">
        Рискът е перцентилът на клетката 500 × 500 м около адреса (най-рисковите 20 % са P80 и нагоре). Данни за
        сградата: преброяване 2011.
      </p>
    </div>
  );
}

function Fact({ label, value, hot = false }: { label: string; value: string; hot?: boolean }) {
  return (
    <div className="tile px-3 py-2.5">
      <div className="text-[10px] text-dim">{label}</div>
      <div className={`mt-0.5 font-display text-base font-semibold ${hot ? "text-neon" : ""}`}>{value}</div>
    </div>
  );
}

// Only the hour today, the date as well on any
// other day, so a restoration days away reads so.
function formatWhen(value: string): string {
  const today = new Date().toDateString() === new Date(value).toDateString();
  return today ? formatClock(value) : formatDate(value);
}
