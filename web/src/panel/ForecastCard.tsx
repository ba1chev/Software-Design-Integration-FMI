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
  const usual = forecast.last_week / 7;
  const round = (value: number) => formatNumber(Math.round(value));

  return (
    <div className="tile p-3.5">
      <div className="flex items-center justify-between gap-2 text-xs text-mist">
        <span>Аварии през следващите 7 дни · К4</span>
        {k4 !== null ? (
          <span
            className={k4 >= 0.2 ? "text-mint" : "text-amber"}
            title={`Проверка от ${String(run?.cutoff ?? "").split("-").reverse().slice(0, 2).join(".")}: грешка спрямо наивната прогноза (последните 7 дни), цел ≥ 20 %`}
          >
            −{formatPercent(k4)} грешка
          </span>
        ) : (
          <ExportLink href={exports.forecast}>CSV</ExportLink>
        )}
      </div>
      <div className="mt-3 flex h-14 items-end gap-1.5" aria-hidden>
        {forecast.days.map((day) => (
          <div
            key={day.day}
            className="flex-1 rounded-md"
            style={{
              height: `${Math.max(10, (day.expected / peak) * 100)}%`,
              background: day.expected > usual ? "linear-gradient(#ff4d8d, #ffb547)" : "#ffb547"
            }}
            title={`${day.day}: ${day.expected.toFixed(1).replace(".", ",")} аварии · ${formatTemperature(day.temperature_c)}`}
          />
        ))}
      </div>
      <div className="mt-1 flex gap-1.5 text-[10px] text-faint">
        {forecast.days.map((day) => (
          <span key={day.day} className="flex-1 text-center">
            {weekday.format(new Date(`${day.day}T12:00:00`))}
          </span>
        ))}
      </div>
      <div className="mt-2 flex items-end justify-between gap-2">
        <div className="font-display text-[22px] leading-none font-semibold">
          {round(forecast.total.mean)}{" "}
          <span className="font-sans text-[13px] font-normal text-mist">
            очаквани ({round(forecast.total.low)}–{round(forecast.total.high)})
          </span>
        </div>
        <span className="flex items-center gap-2 text-[11px] text-dim">
          предните 7 дни: {forecast.last_week}
          {k4 !== null && <ExportLink href={exports.forecast}>CSV</ExportLink>}
        </span>
      </div>
    </div>
  );
}
