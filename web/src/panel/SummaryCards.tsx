import type { ModelRun, Summary } from "../api/types";
import { formatDuration, formatNumber, formatTemperature } from "../format";
import KpiCard from "./KpiCard";

// K5: the data must be at most 15 minutes old.
const FRESH_MINUTES = 15;

export default function SummaryCards({ summary, models }: { summary: Summary; models: ModelRun[] | null }) {
  const k3 = models?.find((run) => run.model === "risk")?.metrics.k3;
  const states = summary.outages_by_state;
  const current = (states.active ?? 0) + (states.overdue ?? 0);
  const freshness = summary.freshness_minutes;
  const freshTone =
    freshness === null ? "warn" : freshness <= FRESH_MINUTES ? "good" : freshness <= 30 ? "warn" : "alert";

  return (
    <div className="grid grid-cols-2 gap-2">
      <div className="col-span-2">
        <KpiCard
          label="Жители без отопление"
          tone="alert"
          value={formatNumber(summary.affected_heated_residents)}
          hint={`${formatNumber(summary.affected_buildings)} сгради в засегнатите зони`}
        />
      </div>
      <KpiCard
        label="Текущи прекъсвания"
        value={current}
        hint={
          <>
            {states.overdue ? (
              <span className="font-medium text-violet-700">{states.overdue} просрочени</span>
            ) : (
              "няма просрочени"
            )}
            {states.published ? ` · ${states.published} предстоящи` : ""}
          </>
        }
      />
      <KpiCard
        label="Температура"
        value={formatTemperature(summary.temperature_now_c)}
        hint={`мин. ${formatTemperature(summary.temperature_min_24h_c)} до 24 ч`}
        tone={(summary.temperature_min_24h_c ?? 0) < -5 ? "warn" : "default"}
      />
      <div className="col-span-2">
        <KpiCard
          label="Свежест на данните (К5)"
          tone={freshTone}
          value={freshness === null ? "—" : `преди ${formatDuration(freshness * 60000)}`}
          hint={`цел ≤ ${FRESH_MINUTES} мин · toplo.bg се чете на всеки 15 мин`}
        />
      </div>
      {k3 && (
        <div className="col-span-2">
          <KpiCard
            label="Точност на риска (К3)"
            tone={k3.model >= 0.5 ? "good" : "alert"}
            value={`${Math.round(k3.model * 100)} %`}
            hint={`от новите аварии в топ 20 % клетки · цел ≥ 50 % · само история ${Math.round(
              k3.history * 100
            )} %, само възраст ${Math.round(k3.age * 100)} %`}
          />
        </div>
      )}
    </div>
  );
}
