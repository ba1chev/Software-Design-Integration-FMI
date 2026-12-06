import type { Forecast, ModelRun, Outages, PlanRecommendation, Summary } from "../api/types";
import { formatCompact, formatDate, formatNumber, formatPercent, formatTemperature } from "../format";
import { KIND_LABELS, PIPE_LABELS, STATE_LABELS } from "../labels";

interface ReportProps {
  summary: Summary | null;
  outages: Outages | null;
  forecast: Forecast | null;
  recommendation: PlanRecommendation | null;
  models: ModelRun[] | null;
}

// Rows of the printed tables; the full lists are
// in the CSV exports.
const OUTAGE_ROWS = 20;
const PIECE_ROWS = 15;

// ФИ10: the state of the twin as a printable page,
// saved as PDF from the print dialog of the browser.
export default function Report({ summary, outages, forecast, recommendation, models }: ReportProps) {
  const k3 = models?.find((run) => run.model === "risk")?.metrics.k3;
  const k4 = models?.find((run) => run.model === "forecast")?.metrics.k4;
  const rows = [...(outages?.features ?? [])]
    .map((feature) => feature.properties)
    .sort((a, b) => b.heated_residents - a.heated_residents)
    .slice(0, OUTAGE_ROWS);

  return (
    <article className="mx-auto max-w-[180mm] space-y-5 p-6 text-[11px] leading-snug text-slate-900">
      <header className="border-b border-slate-300 pb-2">
        <div className="text-[10px] font-semibold uppercase tracking-widest text-red-700">Цифров двойник</div>
        <h1 className="text-lg font-semibold">Аварии в топлофикационната мрежа на София</h1>
        <div className="text-slate-500">
          Отчет към {formatDate(new Date().toISOString())} · данни от {formatDate(summary?.last_poll_at ?? null)}
        </div>
      </header>

      {summary && (
        <section>
          <h2 className="mb-1 text-xs font-semibold uppercase text-slate-600">Състояние</h2>
          <table className="w-full">
            <tbody>
              <Row label="Жители без отопление" value={formatNumber(summary.affected_heated_residents)} />
              <Row
                label="Текущи прекъсвания"
                value={`${(summary.outages_by_state.active ?? 0) + (summary.outages_by_state.overdue ?? 0)} (просрочени ${summary.outages_by_state.overdue ?? 0}, предстоящи ${summary.outages_by_state.published ?? 0})`}
              />
              <Row
                label="Температура"
                value={`${formatTemperature(summary.temperature_now_c)}, мин. ${formatTemperature(summary.temperature_min_24h_c)} до 24 ч`}
              />
              {forecast && (
                <Row
                  label="Аварии за 7 дни (К4)"
                  value={`${formatNumber(Math.round(forecast.total.mean))} (${forecast.total.low}–${forecast.total.high}); последните 7 дни ${forecast.last_week}${typeof k4 === "number" ? `; ${formatPercent(k4)} по-малка грешка от наивната прогноза` : ""}`}
                />
              )}
              {k3 && <Row label="Точност на риска (К3)" value={`${formatPercent(k3.model)} от новите аварии в топ 20 % клетки`} />}
            </tbody>
          </table>
        </section>
      )}

      <section>
        <h2 className="mb-1 text-xs font-semibold uppercase text-slate-600">
          Прекъсвания на картата (най-големите {rows.length})
        </h2>
        <table className="w-full">
          <thead className="border-b border-slate-300 text-left text-slate-500">
            <tr>
              <th className="font-normal">Вид</th>
              <th className="font-normal">Място</th>
              <th className="font-normal">Състояние</th>
              <th className="text-right font-normal">Жители на ТЕЦ</th>
              <th className="text-right font-normal">Обявено до</th>
              <th className="text-right font-normal">Прогноза</th>
            </tr>
          </thead>
          <tbody className="divide-y divide-slate-200">
            {rows.map((row) => (
              <tr key={row.id}>
                <td>{KIND_LABELS[row.kind]}</td>
                <td>{row.name ?? row.region ?? "—"}</td>
                <td>{STATE_LABELS[row.state]}</td>
                <td className="text-right tabular-nums">{formatNumber(row.heated_residents)}</td>
                <td className="text-right">{formatDate(row.expected_until)}</td>
                <td className="text-right">{formatDate(row.predicted_until)}</td>
              </tr>
            ))}
          </tbody>
        </table>
      </section>

      {recommendation && (
        <section className="break-inside-avoid">
          <h2 className="mb-1 text-xs font-semibold uppercase text-slate-600">
            Препоръка за подмяна при {recommendation.budget_km} км
          </h2>
          <p className="mb-1">
            Избегнати жители-часове без отопление (К1) годишно: препоръка{" "}
            {formatCompact(recommendation.avoided_recommended)} ({formatNumber(recommendation.recommended_km)} км),
            подмяна по възраст {formatCompact(recommendation.avoided_age)} ({formatNumber(recommendation.age_km)} км), от
            очаквани {formatCompact(recommendation.base_k1)}.
          </p>
          <table className="w-full">
            <thead className="border-b border-slate-300 text-left text-slate-500">
              <tr>
                <th className="font-normal">#</th>
                <th className="font-normal">Район</th>
                <th className="font-normal">Тръба</th>
                <th className="text-right font-normal">Дължина, м</th>
                <th className="text-right font-normal">Риск</th>
                <th className="text-right font-normal">К1 / год.</th>
              </tr>
            </thead>
            <tbody className="divide-y divide-slate-200">
              {recommendation.recommended.slice(0, PIECE_ROWS).map((piece, index) => (
                <tr key={piece.id}>
                  <td>{index + 1}</td>
                  <td>{piece.district ?? "—"}</td>
                  <td>{PIPE_LABELS[piece.kind]}</td>
                  <td className="text-right tabular-nums">{formatNumber(piece.length_m)}</td>
                  <td className="text-right tabular-nums">P{Math.round(piece.percentile)}</td>
                  <td className="text-right tabular-nums">{formatCompact(piece.value)}</td>
                </tr>
              ))}
            </tbody>
          </table>
        </section>
      )}

      <footer className="border-t border-slate-300 pt-2 text-[10px] text-slate-500">
        Данни: toplo.bg (+ Wayback Machine) · Sofiaplan · Open-Meteo · НСИ 2011. Пълните списъци са в CSV експорта на
        Twin API (/api/export).
      </footer>
    </article>
  );
}

function Row({ label, value }: { label: string; value: string }) {
  return (
    <tr>
      <td className="w-44 py-0.5 text-slate-500">{label}</td>
      <td className="py-0.5">{value}</td>
    </tr>
  );
}
