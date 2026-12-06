import type { ModelRun, Summary } from "../api/types";
import { formatNumber, formatPercent, formatTemperature } from "../format";

// K5: the data must be at most 15 minutes old.
const FRESH_MINUTES = 15;

type Tone = "good" | "warn" | "alert";

const TONES: Record<Tone, string> = {
  good: "text-mint",
  warn: "text-amber",
  alert: "text-neon"
};

interface SummaryCardsProps {
  summary: Summary;
  models: ModelRun[] | null;
}

// The state of the network in two tinted tiles, and
// how much the twin can be trusted in three small
// ones: risk (K3), restoration (K2) and data (K5).
export default function SummaryCards({ summary, models }: SummaryCardsProps) {
  const states = summary.outages_by_state;
  const current = (states.active ?? 0) + (states.overdue ?? 0);

  return (
    <div className="space-y-2.5">
      <div className="grid grid-cols-2 gap-2.5">
        <div className="rounded-2xl bg-neon/12 p-3.5 ring-1 ring-neon/20">
          <div className="text-xs text-pink-200/90">Текущи прекъсвания</div>
          <div className="mt-1.5 font-display text-[28px] leading-none font-semibold">{current}</div>
          <div className="mt-1.5 text-xs text-mist">
            {states.overdue ? <span className="text-violet-300">{states.overdue} просрочени</span> : "няма просрочени"}
            {states.published ? ` · ${states.published} предстоящи` : ""}
          </div>
        </div>
        <div className="rounded-2xl bg-cyan/10 p-3.5 ring-1 ring-cyan/15">
          <div className="text-xs text-cyan-200/90">Навън</div>
          <div className="mt-1.5 font-display text-[28px] leading-none font-semibold">
            {formatTemperature(summary.temperature_now_c, "°")}
          </div>
          <div className="mt-1.5 text-xs text-mist">мин. {formatTemperature(summary.temperature_min_24h_c, "°")} до 24 ч</div>
        </div>
      </div>
      <div className="grid grid-cols-3 gap-2">
        <Risk models={models} />
        <Restoration models={models} />
        <Freshness minutes={summary.freshness_minutes} buildings={summary.affected_buildings} />
      </div>
    </div>
  );
}

function Gauge({ label, value, hint, tone, title }: { label: string; value: string; hint: string; tone: Tone; title: string }) {
  return (
    <div className="tile px-3 py-2.5" title={title}>
      <div className="text-[10px] tracking-[0.14em] text-dim uppercase">{label}</div>
      <div className={`mt-1 font-display text-lg leading-none font-semibold ${TONES[tone]}`}>{value}</div>
      <div className="mt-1 truncate text-[10px] text-faint">{hint}</div>
    </div>
  );
}

function Risk({ models }: { models: ModelRun[] | null }) {
  const k3 = models?.find((run) => run.model === "risk")?.metrics.k3;
  if (!k3) {
    return <Gauge label="Риск · К3" value="—" hint="обучава се" tone="warn" title="Точност на риска" />;
  }
  return (
    <Gauge
      label="Риск · К3"
      value={`${Math.round(k3.model * 100)} %`}
      hint="цел ≥ 50 %"
      tone={k3.model >= 0.5 ? "good" : "alert"}
      title={`Дял на новите аварии в най-рисковите 20 % клетки. Само история ${Math.round(k3.history * 100)} %, само възраст ${Math.round(k3.age * 100)} %.`}
    />
  );
}

// K2 is reported once enough restored outages
// have a known end; until then the tile counts.
function Restoration({ models }: { models: ModelRun[] | null }) {
  const metrics = models?.find((run) => run.model === "restoration")?.metrics;
  if (!metrics) {
    return <Gauge label="Край · К2" value="—" hint="обучава се" tone="warn" title="Прогноза на възстановяването" />;
  }
  const k2 = typeof metrics.k2 === "number" ? metrics.k2 : null;
  const evaluated = Number(metrics.evaluated ?? 0);
  const needed = Number(metrics.min_evaluated ?? 30);
  return k2 !== null ? (
    <Gauge
      label="Край · К2"
      value={`+${formatPercent(k2)}`}
      hint={`${evaluated} възстановявания`}
      tone={k2 >= 0.2 ? "good" : "warn"}
      title={`Прогнозата на края е с ${formatPercent(k2)} по-точна от обявеното време. Цел ≥ 20 %.`}
    />
  ) : (
    <Gauge
      label="Край · К2"
      value={`${evaluated}/${needed}`}
      hint="събира данни"
      tone="warn"
      title="Възстановявания с точен край, нужни за оценка. Дотогава прогнозата тръгва от обявеното време."
    />
  );
}

function Freshness({ minutes, buildings }: { minutes: number | null; buildings: number }) {
  const tone: Tone = minutes === null ? "warn" : minutes <= FRESH_MINUTES ? "good" : minutes <= 30 ? "warn" : "alert";
  return (
    <Gauge
      label="Данни · К5"
      value={minutes === null ? "—" : minutes < 60 ? `${Math.round(minutes)} мин` : `${Math.round(minutes / 60)} ч`}
      hint={`${formatNumber(buildings)} сгради`}
      tone={tone}
      title={`Възраст на данните от toplo.bg, цел ≤ ${FRESH_MINUTES} мин. ${formatNumber(buildings)} сгради са в засегнатите зони.`}
    />
  );
}
