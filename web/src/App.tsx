import { useMemo, useState } from "react";

import { api, exports } from "./api/client";
import type { Address, ChatTurn, PlanPieces, PlanRecommendation, Selection } from "./api/types";
import { usePolling } from "./hooks/usePolling";
import { useQuery } from "./hooks/useQuery";
import type { LayerGroup } from "./map/mapLayers";
import TwinMap from "./map/TwinMap";
import AddressDetails from "./panel/AddressDetails";
import AddressSearch from "./panel/AddressSearch";
import AssistantPanel from "./panel/AssistantPanel";
import ExportLink from "./panel/ExportLink";
import LayerToggles from "./panel/LayerToggles";
import Legend from "./panel/Legend";
import OutageDetails from "./panel/OutageDetails";
import OutageList from "./panel/OutageList";
import PlanPanel from "./panel/PlanPanel";
import Report from "./panel/Report";
import RiskDetails from "./panel/RiskDetails";
import SummaryCards from "./panel/SummaryCards";

// The collector reads toplo.bg every 15 minutes,
// so a minute is fresh enough for the screen.
const LIVE_MS = 60_000;
const SLOW_MS = 5 * 60_000;
const STATIC_MS = 60 * 60_000;

type Tab = "monitor" | "plan" | "assistant";
const TABS: { id: Tab; label: string }[] = [
  { id: "monitor", label: "Наблюдение" },
  { id: "plan", label: "Сценарии" },
  { id: "assistant", label: "AI асистент" }
];

export default function App() {
  const summary = usePolling(api.summary, LIVE_MS);
  const outages = usePolling(api.outages, LIVE_MS);
  const districts = usePolling(api.districts, SLOW_MS);
  const network = usePolling(api.network, STATIC_MS);
  // The models are retrained by a job, so the
  // risk layer changes rarely.
  const risk = usePolling(api.risk, SLOW_MS);
  const models = usePolling(api.models, SLOW_MS);
  const forecast = usePolling(api.forecast, SLOW_MS);

  const [tab, setTab] = useState<Tab>("monitor");
  const [budgetKm, setBudgetKm] = useState(10);
  const recommendation = useQuery(() => api.recommendations(budgetKm), String(budgetKm));
  const plan = useMemo(() => planPieces(recommendation.data), [recommendation.data]);
  const districtNames = useMemo(
    () => (districts.data?.features?.map((feature) => feature.properties.name) ?? []).sort((a, b) => a.localeCompare(b, "bg")),
    [districts.data]
  );

  // Kept here, so the conversation survives a
  // switch to another tab and back.
  const [turns, setTurns] = useState<ChatTurn[]>([]);
  const [selection, setSelection] = useState<Selection>(null);
  const [place, setPlace] = useState<Address | null>(null);
  const [visible, setVisible] = useState<Record<LayerGroup, boolean>>({
    outages: true,
    risk: false,
    districts: true,
    network: true,
    plan: false
  });

  // The plan is read against the risk, so both
  // layers come on with the planning tab.
  const openTab = (next: Tab) => {
    setTab(next);
    setSelection(null);
    setPlace(null);
    if (next === "plan") {
      setVisible((value) => ({ ...value, risk: true, plan: true }));
    }
  };

  const outage =
    selection?.kind === "outage"
      ? outages.data?.features?.find((feature) => feature.properties.id === selection.id)
      : undefined;
  const cell =
    selection?.kind === "cell"
      ? risk.data?.features?.find((feature) => feature.properties.id === selection.id)
      : undefined;
  const selectOutage = (id: string) => setSelection({ kind: "outage", id });
  const error = summary.error ?? outages.error;

  return (
    <>
      <div className="relative h-full overflow-hidden print:hidden">
        <TwinMap
          outages={outages.data}
          districts={districts.data}
          network={network.data}
          risk={risk.data}
          plan={plan}
          visible={visible}
          selection={selection}
          onSelect={(next) => {
            setSelection(next);
            setPlace(null);
          }}
          place={place}
        />

        <aside className="absolute inset-y-3 left-3 flex w-[400px] flex-col overflow-hidden rounded-2xl bg-white/95 shadow-xl ring-1 ring-slate-200 backdrop-blur">
          <header className="border-b border-slate-100 px-4 pt-4 pb-3">
            <div className="text-[11px] font-semibold uppercase tracking-widest text-red-700">
              Цифров двойник
            </div>
            <div className="flex items-start justify-between gap-2">
              <h1 className="text-lg font-semibold leading-tight text-slate-900">
                Аварии в топлофикационната мрежа на София
              </h1>
              <button
                type="button"
                onClick={() => window.print()}
                className="mt-0.5 shrink-0 rounded-md px-2 py-0.5 text-[11px] font-medium text-slate-500 ring-1 ring-slate-200 hover:bg-slate-50"
                title="Отчет за печат или запис като PDF"
              >
                Отчет PDF
              </button>
            </div>
            <nav className="mt-3 flex rounded-lg bg-slate-100 p-0.5" aria-label="Изгледи">
              {TABS.map((item) => (
                <button
                  key={item.id}
                  type="button"
                  onClick={() => openTab(item.id)}
                  aria-pressed={tab === item.id}
                  className={`flex-1 rounded-md px-3 py-1 text-xs font-medium transition ${
                    tab === item.id ? "bg-white text-slate-900 shadow-sm" : "text-slate-500 hover:text-slate-700"
                  }`}
                >
                  {item.label}
                </button>
              ))}
            </nav>
            {error && (
              <div className="mt-2 rounded-lg bg-red-50 px-3 py-2 text-xs text-red-700">
                Няма връзка с Twin API. Показани са последните заредени данни.
              </div>
            )}
          </header>

          {tab === "assistant" && !outage && !cell ? (
            <AssistantPanel turns={turns} onTurns={setTurns} />
          ) : (
            <div className="min-h-0 flex-1 overflow-y-auto">
              {place && !outage ? (
                <AddressDetails address={place} onOutage={selectOutage} onClose={() => setPlace(null)} />
              ) : outage ? (
                <OutageDetails outage={outage.properties} onClose={() => setSelection(null)} />
              ) : cell ? (
                <RiskDetails cell={cell.properties} onClose={() => setSelection(null)} />
              ) : tab === "plan" ? (
                <PlanPanel
                  budgetKm={budgetKm}
                  onBudget={setBudgetKm}
                  recommendation={recommendation.data}
                  loading={recommendation.loading}
                  models={models.data}
                  districts={districtNames}
                  selectedId={selection?.kind === "piece" ? selection.id : null}
                  onSelect={(id) => setSelection({ kind: "piece", id })}
                />
              ) : (
                <>
                  <section className="space-y-3 px-4 py-3">
                    <AddressSearch
                      onPick={(address) => {
                        setSelection(null);
                        setPlace(address);
                      }}
                    />
                    {summary.data ? (
                      <SummaryCards summary={summary.data} models={models.data} forecast={forecast.data} />
                    ) : (
                      <Skeleton />
                    )}
                    <LayerToggles
                      visible={visible}
                      onToggle={(group) => setVisible((value) => ({ ...value, [group]: !value[group] }))}
                    />
                  </section>
                  <section className="border-t border-slate-100">
                    <div className="flex items-baseline justify-between px-4 pt-3 pb-1">
                      <h2 className="text-xs font-semibold uppercase tracking-wide text-slate-500">
                        Прекъсвания
                      </h2>
                      <span className="flex items-center gap-2 text-xs text-slate-400">
                        <ExportLink href={exports.outages}>CSV</ExportLink>
                        жители на ТЕЦ
                      </span>
                    </div>
                    {outages.data && (
                      <OutageList
                        outages={outages.data}
                        selectedId={selection?.kind === "outage" ? selection.id : null}
                        onSelect={selectOutage}
                      />
                    )}
                  </section>
                </>
              )}
            </div>
          )}

          {tab !== "assistant" && (
            <footer className="border-t border-slate-100 px-4 py-2 text-[11px] text-slate-400">
              Данни: toplo.bg (+ Wayback Machine) · Sofiaplan · Open-Meteo · НСИ 2011
            </footer>
          )}
        </aside>

        <div className="pointer-events-none absolute top-24 right-3">
          <Legend risk={visible.risk} plan={visible.plan} />
        </div>
      </div>
      <div className="hidden print:block">
        <Report
          summary={summary.data}
          outages={outages.data}
          forecast={forecast.data}
          recommendation={recommendation.data}
          models={models.data}
        />
      </div>
    </>
  );
}

// Both plans as one layer; the age plan is drawn
// under the recommendation where they overlap.
function planPieces(recommendation: PlanRecommendation | null): PlanPieces | null {
  if (!recommendation) {
    return null;
  }
  const feature = (plan: "recommended" | "age") => (piece: PlanRecommendation["age"][number]) => ({
    type: "Feature" as const,
    geometry: piece.geometry,
    properties: { id: piece.id, plan }
  });
  return {
    type: "FeatureCollection",
    features: [...recommendation.age.map(feature("age")), ...recommendation.recommended.map(feature("recommended"))]
  };
}

function Skeleton() {
  return (
    <div className="grid animate-pulse grid-cols-2 gap-2">
      <div className="col-span-2 h-20 rounded-xl bg-slate-100" />
      <div className="h-20 rounded-xl bg-slate-100" />
      <div className="h-20 rounded-xl bg-slate-100" />
    </div>
  );
}
