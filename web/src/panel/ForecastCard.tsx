import { exports } from "../api/client";
import type { Forecast, ModelRun } from "../api/types";
import { formatNumber, formatPercent, formatTemperature } from "../format";
import ExportLink from "./ExportLink";

const weekday = new Intl.DateTimeFormat("bg-BG", { weekday: "short", timeZone: "Europe/Sofia" });

// K4: expected accidents for the next seven days
// next to the naive guess, the last seven days.
export default function ForecastCard({ forecast, models }: { forecast: Forecast; models: ModelRun[] | null }) {
  const run = models?.find((item) => item.model === "forecast")?.metrics;
  const k4 = typeof run?.k4 === "number" ? run.k4 : null;
  const peak = Math.max(...forecast.days.map((day) => day.expected), 0.01);
  const round = (value: number) => formatNumber(Math.round(value));

  return (
    <div className="rounded-xl bg-slate-50 px-3 py-2.5 ring-1 ring-slate-200/70">
      <div className="flex items-center justify-between">
        <span className="text-[11px] font-medium uppercase tracking-wide text-slate-500">
          Аварии през следващите 7 дни (К4)
        </span>
        <ExportLink href={exports.forecast}>CSV</ExportLink>
      </div>
      <div className="mt-0.5 flex items-baseline gap-2">
        <span className="text-xl font-semibold tabular-nums text-slate-900">{round(forecast.total.mean)}</span>
        <span className="text-xs text-slate-500">
          ({round(forecast.total.low)}–{round(forecast.total.high)}) · последните 7 дни {forecast.last_week}
        </span>
      </div>
      <div className="mt-2 flex h-10 items-end gap-1" aria-hidden>
        {forecast.days.map((day) => (
          <div
            key={day.day}
            className="flex-1 rounded-t bg-amber-300"
            style={{ height: `${Math.max(8, (day.expected / peak) * 100)}%` }}
            title={`${day.day}: ${day.expected.toFixed(1)} · ${formatTemperature(day.temperature_c)}`}
          />
        ))}
      </div>
      <div className="mt-0.5 flex gap-1 text-[10px] text-slate-400">
        {forecast.days.map((day) => (
          <span key={day.day} className="flex-1 text-center">
            {weekday.format(new Date(`${day.day}T12:00:00`))}
          </span>
        ))}
      </div>
      <div className="mt-1 text-xs text-slate-500">
        {k4 !== null ? (
          <>
            Проверка от {String(run?.cutoff ?? "").split("-").reverse().slice(0, 2).join(".")}:{" "}
            <span className={k4 >= 0.2 ? "font-medium text-emerald-700" : "font-medium text-amber-700"}>
              {formatPercent(k4)} по-малка грешка
            </span>{" "}
            от наивната прогноза · цел ≥ 20 %
          </>
        ) : (
          "Проверката на прогнозата се изчислява при обучението на моделите."
        )}
      </div>
    </div>
  );
}
